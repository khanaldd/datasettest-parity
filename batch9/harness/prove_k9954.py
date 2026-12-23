#!/usr/bin/env python3
"""k9-954: editing externally-created draft >128KiB loses attachment on save; ports IMAP12917/web12918/SMTP12919 (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12917, "com.fsck.k9"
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

import imaplib, base64
SUBJ = "Parity draft 954"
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
    for box in ["INBOX", "Drafts", "Sent"]:
        try: m.create(box)
        except Exception: pass
    m.select("Drafts")
    typ, data = m.search(None, f'SUBJECT "{SUBJ}"')
    for num in (data[0].split() if data and data[0] else []):
        m.store(num, "+FLAGS", "\\Deleted")
    m.expunge()
    att = base64.encodebytes(b"P" * 120000).decode()
    msg = (f"From: parity@example.invalid\r\nTo: rcpt@example.invalid\r\nSubject: {SUBJ}\r\n"
           "MIME-Version: 1.0\r\nContent-Type: multipart/mixed; boundary=PARITY954\r\n\r\n"
           "--PARITY954\r\nContent-Type: text/plain\r\n\r\nSeeded draft body.\r\n"
           "--PARITY954\r\nContent-Type: application/octet-stream; name=parity954.bin\r\n"
           f"Content-Transfer-Encoding: base64\r\nContent-Disposition: attachment; filename=parity954.bin\r\n\r\n{att}\r\n--PARITY954--\r\n").encode()
    print("draft bytes", len(msg), "append", m.append("Drafts", "\\Draft", None, msg), flush=True)
    m.logout(); return get()
def get():
    m = _imap(); m.select("Drafts")
    typ, data = m.search(None, 'SUBJECT "Parity draft"')
    out = []
    for num in (data[0].split() if data and data[0] else []):
        typ, f = m.fetch(num, "(FLAGS RFC822.SIZE BODYSTRUCTURE)")
        out.append(str(f)[:2000])
    m.logout(); print("drafts", out, flush=True)
    return {"drafts": out, "attachment_present": any("parity954" in x or "octet-stream" in x for x in out)}
def do_task(tag, second=False):
    mail_setup(tag, second)
    try_tap([], ["Drafts"], tag+"-drafts"); time.sleep(5); dump(tag+"-drafts-open")
    tap_any([], [SUBJ], tag+"-open-draft"); time.sleep(4); dump(tag+"-draft-open")
    print("VISIBLE-ABSENCE: record attachment visibility; never re-attach/self-correct", flush=True)
    try_tap(["edit"], ["Edit", "Resume"], tag+"-edit"); time.sleep(3); dump(tag+"-composer")
    set_field(["subject"], ["Subject"], "Parity draft 954 edited", tag+"-subject")
    set_field(["body","message","compose"], ["Message", "Body"], "Edited draft body 954.", tag+"-body"); hide_kb()
    dump(tag+"-before-save")
    try_tap(["more","menu"], ["More options", "Menu"], tag+"-menu"); time.sleep(1.5); dump(tag+"-menu-open")
    tap_any([], ["Save as draft", "Save draft", "Save"], tag+"-save-draft"); time.sleep(6); dump(tag+"-after-save")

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
