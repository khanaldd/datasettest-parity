#!/usr/bin/env python3
"""k9-1250: reply+send does not set Answered flag on original; ports IMAP12910/web12911/SMTP12912 (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12910, "com.fsck.k9"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def mail_setup(tag, second=False):
    # account setup excluded from action count; plain IMAP/SMTP security None
    r = dump(tag+"-setup0"); print("SETUP UI", texts(r), flush=True)
    for lab in ["Set up a new account", "Add account", "Next", "Manual setup", "Manual"]:
        if find(r, substr=lab):
            try_tap([], [lab], tag+"-entry"); time.sleep(2); break
    dump(tag+"-setup1")
    for labs, val, name in [(["Email address","Email"], "parity@example.invalid", "email"),
                            (["Password"], PASS, "pass"),
                            (["IMAP server","Incoming server","Server"], "10.0.2.2", "imap-host"),
                            (["Port"], str(PORT), "imap-port"),
                            (["Username","User name"], USER, "user"),
                            (["SMTP server","Outgoing server"], "10.0.2.2", "smtp-host")]:
        try: set_field([], labs, val, tag+"-"+name); hide_kb()
        except Exception as e: print("setup field miss", name, e, flush=True)
        dump(tag+"-setup-"+name)
    for lab in ["None", "No encryption", "Security: None"]:
        try_tap([], [lab], tag+"-security-none"); time.sleep(1)
    for lab in ["Next", "Done", "Save", "Finish"]:
        if try_tap([], [lab], tag+"-setup-next"): time.sleep(4); dump(tag+"-setup-after-"+lab.lower())
    dump(tag+"-ready")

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
    return {"original_flags": out, "answered": any("Answered" in x for x in out)}
def do_task(tag, second=False):
    mail_setup(tag, second)
    try_tap([], ["INBOX", "Inbox"], tag+"-inbox"); time.sleep(4); dump(tag+"-inbox-open")
    tap_any([], [SUBJ], tag+"-open-msg"); time.sleep(3); dump(tag+"-msg-open")
    tap_any(["reply"], ["Reply"], tag+"-reply"); time.sleep(3); dump(tag+"-composer")
    set_field(["body","message","compose"], ["Message", "Body"], "Parity reply 1250", tag+"-body"); hide_kb()
    dump(tag+"-before-save")
    tap_any(["send"], ["Send"], tag+"-send"); time.sleep(6); dump(tag+"-after-save")
    try_tap([], ["Refresh", "Check mail"], tag+"-refresh"); time.sleep(5); dump(tag+"-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    pass  # setup inside do_task (mail_setup)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
