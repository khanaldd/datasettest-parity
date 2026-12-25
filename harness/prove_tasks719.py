#!/usr/bin/env python3
"""tasks-719 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B ~5.
Bug: completing CalDAV task sets STATUS:COMPLETED, PERCENT-COMPLETE stays 0.
Right: 100. Direct CalDAV (no DAVx5); cleartext exact-tag gate at login -
if http refused, REJECT (no https waiver, bug.md).
Seed: NC31 + Tasks web gate, MKCALENDAR parity719, PUT VTODO percent 0.
Check: CalDAV GET PERCENT-COMPLETE + STATUS."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
_dismiss_orig = dismiss_dialogs
def dismiss_dialogs(r, tag):
    try:
        return _dismiss_orig(r, tag)
    except Exception as e:
        print("dismiss tolerant", e, flush=True); return dump(tag + "-dismiss-retry")
from nc_common import (nc_client, enable_app, mkcalendar, all_ics,
                       delete_matching, ics_field)

PORT, PKG = 12607, "org.tasks"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE = "Parity percent task"
ICS = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//719//EN\r\n"
       "BEGIN:VTODO\r\nUID:parity719@example.com\r\n"
       "DTSTAMP:20260101T000000Z\r\nSUMMARY:Parity percent task\r\n"
       "STATUS:NEEDS-ACTION\r\nPERCENT-COMPLETE:0\r\nEND:VTODO\r\nEND:VCALENDAR\r\n")

def seed():
    c = nc_client(PORT); enable_app(c, "tasks")
    mkcalendar(c, USER, "parity719", "Parity719", components="VTODO")
    delete_matching(c, USER, ["parity719"], TITLE)
    path = f"/remote.php/dav/calendars/{USER}/parity719/parity719.ics"
    print("put vtodo", c.req("PUT", path, ICS.encode(),
          {"Content-Type": "text/calendar"})[0], flush=True)
    out = get()
    if out.get("percent_complete") != "0":
        raise RuntimeError(f"SEED GATE: expected PERCENT-COMPLETE 0, got {out}")
    return out

def get():
    c = nc_client(PORT)
    for cal, href, txt in all_ics(c, USER, ["parity719"]):
        if TITLE in txt:
            out = {"percent_complete": ics_field(txt, "PERCENT-COMPLETE"),
                   "status": ics_field(txt, "STATUS")}
            print("vtodo", out, "completed", ics_field(txt, "COMPLETED"), flush=True); return out
    return {"percent_complete": None}


def tasks_setup(tag):
    """51300750439: Tasks opens on My Tasks (local), no account form.
    Walk More options -> Settings -> Accounts/Add CalDAV, dumping each
    screen, until a server/user/pass form appears; then fill it."""
    for step in range(12):
        r = dump(tag + f"-walk{step}"); r = dismiss_dialogs(r, tag)
        print("TASKS WALK", step, texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if len(edits) >= 2 and any(k in t.lower() for k in ("server", "url", "username", "password", "caldav")):
            break
        acted = False
        for lab in ["Add account", "CalDAV", "Accounts", "Account", "Synchronization", "Settings",
                    "Add CalDAV account", "Sign in", "Log in"]:
            if exact_nodes(r, lab):
                print("tasks walk tap", lab, flush=True)
                try_tap([], [lab], tag + f"-walk{step}-tap"); time.sleep(2.5); acted = True; break
        if acted: continue
        if exact_nodes(r, "More options"):
            try_tap([], ["More options"], tag + f"-walk{step}-more"); time.sleep(2); continue
        # drawer: swipe from left edge
        # old UI (6.0.6): tap outside closes menu, hamburger top-left.
        # (1407 new UI is bottom-left; do not share this change.)
        adb("shell", "input", "tap", "300", "1400"); time.sleep(1)
        adb("shell", "input", "tap", "75", "200"); time.sleep(2)
        r = dump(tag + "-drawer-probe")
        if not exact_nodes(r, "Settings"):
            adb("shell", "input", "swipe", "30", "1200", "800", "1200", "500"); time.sleep(2)
        r = dump(tag + f"-walk{step}-drawer"); print("TASKS DRAWER", texts(r), flush=True)
        if not any(exact_nodes(r, lab) for lab in ("Settings", "Accounts", "Add account")):
            raise RuntimeError(f"tasks setup gate: no route to account form ui={texts(r)}")
    else:
        raise RuntimeError("tasks setup gate: account form never appeared")
    # Fill form: server URL first if present, then user, then pass.
    try:
        set_field(["server", "url", "host", "address"],
                  ["Server URL", "Server", "URL", "Host", "Address"],
                  APP_URL + "/remote.php/dav/", tag + "-server")  # 51734843859 root URL save no-op; dav path per tasks1407
    except Exception as e:
        print("tasks server field miss, trying bare URL", e, flush=True)
        set_field(["server", "url"], ["Server"], APP_URL, tag + "-server2")
    set_field(["username", "user", "email"], ["Username", "User name", "Email"], USER, tag + "-user")
    set_field(["password"], ["Password"], PASS, tag + "-pass")
    try: set_field_by_rid("name", "ParityAcct", tag + "-acct-name")
    except Exception as e: print("acct name miss", e, flush=True)
    hide_kb(); dump(tag + "-setup-filled")
    swipe("up", tag + "-form-scroll"); time.sleep(1); dump(tag + "-form-scrolled")
    # 51347024521: submit is save icon top-left (72,200); tap_any "Add"
    # matched the "Add account" title. Tap icon if that title is present.
    hide_kb(); time.sleep(1)
    adb("shell", "input", "swipe", "540", "1800", "540", "700", "400"); time.sleep(1.5)
    r = dump(tag + "-form-scroll"); print("FORM SCROLL", texts(r), flush=True)
    if exact_nodes(r, "Unknown"):
        try_tap([], ["Unknown"], tag + "-server-type"); time.sleep(2)
        r = dump(tag + "-server-types"); print("SERVER TYPES", texts(r), flush=True)
        try_tap([], ["Nextcloud"], tag + "-nextcloud-type"); time.sleep(2)
    r = dump(tag + "-submit-probe2")
    if exact_nodes(r, "Add account"):
        for attempt in range(3):
            adb("shell", "input", "tap", "72", "200"); print("tasks submit via save icon", attempt, flush=True)
            time.sleep(6); r = dump(tag + f"-after-submit{attempt}")
            print("AFTER SUBMIT", texts(r), flush=True)
            if not exact_nodes(r, "Add account"):
                break
    else:
        tap_any(["login", "connect", "save", "done", "next"],
                ["Log in", "Login", "Sign in", "Connect", "Save", "Done", "Next"],
                tag + "-submit")
    time.sleep(8); r = dump(tag + "-after-setup"); print("TASKS AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    for lab in ["OK", "Allow", "Continue", "Skip", "Done"]:
        if exact_nodes(r, lab):
            try_tap([], [lab], tag + "-post"); time.sleep(3); r = dump(tag + "-post2"); break
    print("TASKS READY UI", texts(r), flush=True)

def do_task(tag, second=False):
    # open synced list / seeded task (labels explore-locked, era UI)
    if try_tap([], ["Parity719"], tag + "-list"):
        time.sleep(2); dump(tag + "-list-detail")
    tap_any([], [TITLE], tag + "-open"); time.sleep(2); dump(tag + "-detail")
    dump(tag + "-before-save")
    if second:  # alt: complete from list checkbox without opening detail
        adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1.5)
        long_press_text(TITLE, tag + "-longpress")
        tap_any([], ["Complete", "Mark complete", "Completed"], tag + "-complete-alt")
    else:
        tap_any(["complete", "checkbox", "check"],
                ["Complete", "Mark complete", "Completed", "Done"],
                tag + "-complete")
    time.sleep(2); dump(tag + "-after-save")
    try_tap([], ["OK", "Yes", "Confirm"], tag + "-confirm"); time.sleep(1)
    try_tap([], ["Sync", "Refresh"], tag + "-sync")
    for i in range(10):
        time.sleep(4)
        if get().get("status") == "COMPLETED": break
    dump(tag + "-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    tasks_setup(tag); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
