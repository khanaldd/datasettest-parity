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

def mail_setup(tag, second=False):
    k9_setup(tag, 12910, 12912, grant=False)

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
    try_tap([], ["INBOX", "Inbox"], tag+"-inbox"); time.sleep(4); dump(tag+"-inbox-open")
    tap_any([], [SUBJ], tag+"-open-msg"); time.sleep(3); dump(tag+"-msg-open")
    if second:
        # Second route: overflow menu -> Reply (fallback direct Reply).
        if try_tap([], ["More options"], tag+"-overflow"):
            time.sleep(2); dump(tag+"-overflow-open")
        if not try_tap(["reply"], ["Reply"], tag+"-reply2"):
            tap_any(["reply"], ["Reply"], tag+"-reply")
    else:
        tap_any(["reply"], ["Reply"], tag+"-reply")
    time.sleep(3); dump(tag+"-composer")
    set_field(["body","message","compose"], ["Message", "Body"], "Parity reply 1250", tag+"-body"); hide_kb()
    dump(tag+"-before-save")
    tap_any(["send"], ["Send"], tag+"-send"); time.sleep(6); dump(tag+"-after-save")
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
