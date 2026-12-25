#!/usr/bin/env python3
"""k9-1250: reply+send does not set Answered flag on original; ports IMAP12910/web12911/SMTP12912 (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import k9_setup, dismiss_anr
PORT, PKG = 12910, "com.fsck.k9"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def _exact_rid(r, rid):
    return [n for n in nodes(r)
            if (n.get("resource-id") or "").endswith("/" + rid)]
def tap_rid_exact(rid, name):
    r = dump(name + "-probe"); print("UI", name, texts(r)[:12], flush=True)
    hit = _exact_rid(r, rid)
    if hit and hit[0].get("enabled") == "false":
        raise RuntimeError(f"k9 gate: rid {rid} disabled at {name} ui={texts(r)}")
    if not hit:
        raise RuntimeError(f"k9 gate: rid {rid} absent at {name} ui={texts(r)}")
    tap_node(hit[0]); time.sleep(2.5)
def fill_rid_exact(rid, val, name):
    r = dump(name + "-probe")
    hit = [n for n in _exact_rid(r, rid) if "EditText" in n.get("class", "")]
    if not hit:
        raise RuntimeError(f"k9 gate: field {rid} absent at {name} ui={texts(r)}")
    tap_node(hit[0]); time.sleep(0.8); clear_field(); type_value(val)
    hide_kb(); time.sleep(0.8)
    r = dump(name + "-check")
    got = [n.get("text") or "" for n in _exact_rid(r, rid)]
    masked = got and set(got[0]) <= {"\u2022", "*"} and got[0]
    print("FIELD", name, rid, "ok" if (val in got or masked) else got,
          flush=True)
    if val not in got and not masked:
        raise RuntimeError(f"k9 gate: field {rid}={got} want set at {name}")
def server_screen(tag, kind, port):
    # Security first: choosing None resets the port field, so port
    # must be typed after it (51715186915: port stayed 993/465,
    # connect to 10.0.2.2:143 failed, walker looped adding accounts;
    # substring rid also matched account_server_label before the
    # field, and password was typed into username).
    tap_rid_exact("account_security_type", tag + f"-{kind}-sec")
    tap_any([], ["None"], tag + f"-{kind}-sec-none"); time.sleep(2)
    fill_rid_exact("account_server", "10.0.2.2", tag + f"-{kind}-server")
    fill_rid_exact("account_port", str(port), tag + f"-{kind}-port")
    fill_rid_exact("account_username", USER, tag + f"-{kind}-user")
    fill_rid_exact("account_password", PASS, tag + f"-{kind}-pass")
    r = dump(tag + f"-{kind}-verify")
    vals = {rid: [n.get("text") for n in _exact_rid(r, rid)]
            for rid in ("account_server", "account_port",
                        "account_username", "account_security_type")}
    sec = [n.get("text") for n in nodes(r)
           if (n.get("resource-id") or "").endswith("/text1")]
    print("SERVER VERIFY", kind, vals, "spinner-texts", sec, flush=True)
    tap_rid_exact("next", tag + f"-{kind}-next"); time.sleep(8)
    r = dump(tag + f"-{kind}-after-next")
    t = " ".join((n.get("text") or "") for n in nodes(r))
    print("AFTER NEXT", kind, texts(r)[:10], flush=True)
    if "Setup could not finish" in t or "Cannot connect" in t:
        raise RuntimeError(f"k9 gate: {kind} setup could not finish: {t[:300]}")
def mail_setup(tag, second=False):
    # Deterministic old-K9 (5.108/5.109) account setup by exact rid.
    try_tap([], ["OK"], tag + "-old-android-ok"); time.sleep(2)
    tap_rid_exact("next", tag + "-welcome-next")
    fill_rid_exact("account_email", "parity@example.invalid", tag + "-email")
    # Manual setup stays disabled until password also filled
    # (51722278812 screenshot: both buttons greyed).
    fill_rid_exact("account_password", PASS, tag + "-password0")
    tap_rid_exact("manual_setup", tag + "-manual")
    tap_rid_exact("imap", tag + "-imap-type")
    server_screen(tag, "imap", 12910)
    server_screen(tag, "smtp", 12912)
    tap_rid_exact("next", tag + "-options-next"); time.sleep(3)
    # Done disabled until both name fields filled (51723318397).
    fill_rid_exact("account_description", "Parity", tag + "-acct-name")
    fill_rid_exact("account_name", "Parity", tag + "-your-name")
    tap_rid_exact("done", tag + "-done"); time.sleep(3)
    try_tap([], ["OK"], tag + "-changelog-ok"); time.sleep(3)
    r = dump(tag + "-accounts"); print("ACCOUNTS UI", texts(r)[:14], flush=True)
    if _exact_rid(r, "folders"):
        tap_rid_exact("folders", tag + "-folders"); time.sleep(4)
    r = dump(tag + "-folder-list")
    print("FOLDER UI", texts(r)[:16], flush=True)

import imaplib, email
SUBJ = "Parity original 1250"
def _imap():
    # 51294232640/51294225063: raw IMAP4.abort EOF (wrong container
    # port 143 vs dovecot 2.4 listener 31143). Retry with greeting
    # evidence and a named gate instead of a bare EOF.
    last = None
    for i in range(12):
        try:
            m = imaplib.IMAP4("127.0.0.1", PORT, timeout=10)
            print("imap greeting", m.welcome, flush=True)
            m.login(USER, PASS); return m
        except Exception as e:
            last = e; print("imap try", i, "ERR", repr(e), flush=True)
            time.sleep(5)
    raise RuntimeError(f"imap seed gate: no login on 127.0.0.1:{PORT} after retries: {last!r} (dovecot listener 31143 / USER_PASSWORD, see compose)")
def seed():
    m = _imap()
    for box in ["INBOX", "Sent", "Drafts"]:
        try: m.create(box)
        except Exception: pass
    m.select("INBOX")
    typ, data = m.search(None, f'SUBJECT "{SUBJ}"')
    for num in (data[0].split() if data and data[0] else []):
        m.store(num, "+FLAGS", "\\Deleted")
    m.expunge()
    msg = f"From: sender@example.invalid\r\nTo: parity@example.invalid\r\nSubject: {SUBJ}\r\nMessage-ID: <parity1250@example.invalid>\r\n\r\nPlease reply to this seeded message.\r\n".encode()
    print("append", m.append("INBOX", None, None, msg), flush=True)
    m.logout(); return get()
def get():
    m = _imap(); m.select("INBOX")
    typ, data = m.search(None, f'SUBJECT "{SUBJ}"')
    out = []
    for num in (data[0].split() if data and data[0] else []):
        typ, f = m.fetch(num, "(FLAGS RFC822.SIZE)")
        out.append(str(f))
    m.logout(); print("flags", out, flush=True)
    if not out:
        return {"answered_flag": "unknown"}
    return {"answered_flag": "present" if any("Answered" in x for x in out)
            else "absent"}
def do_task(tag, second=False):
    mail_setup(tag, second)
    if second:
        # Second route navigation: Accounts -> Unified Inbox.
        back(); time.sleep(3); dump(tag+"-accounts2")
        tap_any([], ["Unified Inbox"], tag+"-unified"); time.sleep(4)
        dump(tag+"-unified-open")
    else:
        try_tap([], ["INBOX", "Inbox"], tag+"-inbox"); time.sleep(4)
        dump(tag+"-inbox-open")
    tap_any([], [SUBJ], tag+"-open-msg"); time.sleep(3); dump(tag+"-msg-open")
    # Reply-options icon (double arrow). 51731025948: compose icon
    # is NEW compose, not reply; 51724636101 accidental shortcut
    # route reached Reply-all composer, buggy absent/fixed present.
    tap_rid_exact("single_message_options", tag+"-reply-options")
    time.sleep(3); r = dump(tag+"-reply-menu")
    print("REPLY MENU", texts(r)[:14], flush=True)
    if not _exact_rid(r, "message_content"):
        want = ["Reply", "Reply all"] if second else ["Reply all", "Reply"]
        done = False
        for lab in want:
            if try_tap([], [lab], tag+"-reply-choice"):
                done = True; break
        if not done:
            raise RuntimeError(f"k9 gate: no reply choice ui={texts(r)}")
        time.sleep(3)
    dump(tag+"-composer")
    # Body already focused in composer; tapping its centre after
    # keyboard resize hit To/contact picker (51732702945).
    r = dump(tag+"-body-probe")
    hit = _exact_rid(r, "message_content")
    if not hit:
        raise RuntimeError(f"k9 gate: message_content absent ui={texts(r)}")
    if hit[0].get("focused") != "true":
        import re as _re
        m = _re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                      hit[0].get("bounds") or "")
        x, y = int(m.group(1)) + 60, int(m.group(2)) + 40
        adb("shell", "input", "tap", str(x), str(y)); time.sleep(1.5)
    type_value("Parity reply 1250"); hide_kb(); time.sleep(1)
    r = dump(tag+"-body-check")
    got = [n.get("text") or "" for n in _exact_rid(r, "message_content")]
    print("FIELD body", got, flush=True)
    if not any("Parity reply 1250" in g for g in got):
        raise RuntimeError(f"k9 gate: body not typed got={got} ui={texts(r)[:10]}")
    dump(tag+"-before-save")
    tap_rid_exact("send", tag+"-send"); time.sleep(6); dump(tag+"-after-save")
    try_tap([], ["Refresh", "Check mail"], tag+"-refresh"); time.sleep(5); dump(tag+"-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    # Legacy targetSdk22: pm grant after install + pm clear left a
    # blank, inert permissioncontroller ReviewPermissions screen
    # (51387374513: empty list, Continue/Cancel taps inert x43).
    # Install with -g (auto-grant all runtime perms at install,
    # Appium autoGrantPermissions equivalent) and do NOT pm clear
    # or pm grant afterwards, so review is already satisfied.
    adb("uninstall", PKG)
    r = adb("install", "-g", "-r", apk)
    print("install -g", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout:
        raise RuntimeError("install -g failed " + r.stdout + r.stderr)
    pkg = PKG
    dump_pkg = adb("shell", "dumpsys", "package", PKG).stdout
    print("pkg review/granted lines",
          [ln.strip() for ln in dump_pkg.splitlines()
           if "review" in ln.lower() or "granted=true" in ln][:20],
          flush=True)
    launch(pkg, tag)
    pass  # setup inside do_task (mail_setup)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
