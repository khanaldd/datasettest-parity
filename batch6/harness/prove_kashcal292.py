#!/usr/bin/env python3
"""kashcal-292 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 13-14 actions.
Bug: move event cal1->cal2 + retitle/note in same save; move applies, edits
dropped (Room 1/old note in cal2). Right: Room 2/edited note in cal2.
Seed: NC Calendar app enable, MKCALENDAR parity292a/b, delete prior Room*.
Check: CalDAV GET all .ics, SUMMARY/DESCRIPTION + owning calendar."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, mkcalendar, all_ics, delete_matching, ics_field

PORT, PKG = 12600, "org.onekash.kashcal"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
CALS = ["parity292a", "parity292b"]

def seed():
    c = nc_client(PORT); enable_app(c, "calendar")
    mkcalendar(c, USER, "parity292a", "Parity292A")
    mkcalendar(c, USER, "parity292b", "Parity292B")
    delete_matching(c, USER, CALS, "Room ")
    return get()

def get():
    c = nc_client(PORT); out = []
    for cal, href, txt in all_ics(c, USER, CALS):
        if "Room " in txt:
            out.append({"calendar": cal, "summary": ics_field(txt, "SUMMARY"),
                        "description": ics_field(txt, "DESCRIPTION")})
    print("ics room events", out, flush=True)
    return {"events": out}

def pick_calendar(tag, name):
    if try_tap([], ["Calendar"], tag + "-cal-open"):
        time.sleep(1.5); dump(tag + "-calendars")
        tap_any([], [name], tag + "-cal-pick"); time.sleep(1)

def save(tag):
    hide_kb(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Create"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save")

def do_task(tag, second=False):
    tap_any(["fab", "add", "create"], ["New event", "Add event", "Create", "+"],
            tag + "-new"); time.sleep(2); dump(tag + "-form")
    set_field(["title", "name"], ["Title", "Event title", "Name"], "Room 1", tag + "-title")
    try: set_field(["note", "description"], ["Notes", "Note", "Description"],
                   "old note", tag + "-note")
    except Exception as e: print("note miss", e, flush=True)
    pick_calendar(tag + "-first", "Parity292A")
    save(tag + "-create")
    try_tap([], ["Sync", "Refresh"], tag + "-sync1"); time.sleep(3)
    # reopen + edit: move to cal2 AND retitle/note in the SAME save (bug step)
    tap_any([], ["Room 1"], tag + "-open"); time.sleep(2); dump(tag + "-detail")
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2); dump(tag + "-edit-form")
    if second:  # alt order: retitle first, then calendar
        set_field(["title", "name"], ["Title", "Event title", "Name"], "Room 2", tag + "-retitle")
        pick_calendar(tag + "-move", "Parity292B")
    else:
        pick_calendar(tag + "-move", "Parity292B")
        set_field(["title", "name"], ["Title", "Event title", "Name"], "Room 2", tag + "-retitle")
    try: set_field(["note", "description"], ["Notes", "Note", "Description"],
                   "edited note", tag + "-note2")
    except Exception as e: print("note2 miss", e, flush=True)
    save(tag + "-move-save")
    try_tap([], ["Sync", "Refresh"], tag + "-sync2"); time.sleep(4); dump(tag + "-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(4); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
