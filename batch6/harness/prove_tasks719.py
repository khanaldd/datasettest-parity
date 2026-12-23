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
                   "status": ics_field(txt, "STATUS"),
                   "completed": ics_field(txt, "COMPLETED")}
            print("vtodo", out, flush=True); return out
    return {"percent_complete": None}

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
    setup_server_login(tag, APP_URL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
