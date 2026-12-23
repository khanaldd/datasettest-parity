#!/usr/bin/env python3
"""kashcal-363 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 14 actions.
Bug: duplicated event loses tag (CATEGORIES absent on copy, original keeps).
Right: copy carries CATEGORIES:parity-tag.
Seed: NC Calendar, MKCALENDAR parity363, delete prior title each arm.
Gate: original must carry CATEGORIES in buggy arm or NC tag path differs
(bug.md Radicale fallback ruling). Check: CalDAV GET both .ics."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, mkcalendar, all_ics, delete_matching, ics_field

PORT, PKG = 12601, "org.onekash.kashcal"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE, TAG = "Parity Tagged 363", "parity-tag"

def seed():
    c = nc_client(PORT); enable_app(c, "calendar")
    mkcalendar(c, USER, "parity363", "Parity363")
    delete_matching(c, USER, ["parity363", "personal"], TITLE)
    return get()

def get():
    c = nc_client(PORT); out = []
    for cal, href, txt in all_ics(c, USER, ["parity363", "personal"]):
        if TITLE in txt:
            out.append({"calendar": cal, "uid": ics_field(txt, "UID"),
                        "dtstart": ics_field(txt, "DTSTART"),
                        "categories": ics_field(txt, "CATEGORIES")})
    out.sort(key=lambda e: e["dtstart"] or "")
    print("ics tagged events", out, flush=True)
    return {"events": out,
            "duplicate_categories": out[-1]["categories"] if len(out) > 1 else None}

def save(tag):
    hide_kb(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Create"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save")

def do_task(tag, second=False):
    tap_any(["fab", "add", "create"], ["New event", "Add event", "Create", "+"],
            tag + "-new"); time.sleep(2); dump(tag + "-form")
    set_field(["title", "name"], ["Title", "Event title", "Name"], TITLE, tag + "-title")
    try: set_field(["location"], ["Location"], "Parity Room", tag + "-location")
    except Exception as e: print("location miss", e, flush=True)
    try: set_field(["note", "description"], ["Notes", "Note", "Description"],
                   "parity note 363", tag + "-note")
    except Exception as e: print("note miss", e, flush=True)
    # tag field: label variants explore-locked
    if try_tap([], ["Tags", "Tag", "Categories", "Add tag"], tag + "-tag-open"):
        time.sleep(1.5); dump(tag + "-tag-form")
        try: set_field(["tag", "category"], ["Tag", "Tags", "Category"], TAG, tag + "-tag")
        except Exception as e:
            print("tag field miss, typing", e, flush=True); type_text(TAG, tag + "-tag-type")
        try_tap([], [TAG, "Add", "Done", "OK"], tag + "-tag-confirm"); time.sleep(1)
    else:
        print("TAG GATE: no tag affordance found (explore)", flush=True)
    if try_tap([], ["Calendar"], tag + "-cal-open"):
        time.sleep(1.5); try_tap([], ["Parity363"], tag + "-cal-pick")
    save(tag + "-create")
    try_tap([], ["Sync", "Refresh"], tag + "-sync1"); time.sleep(3)
    mid = get(); print(tag, "mid (original categories gate)", mid, flush=True)
    tap_any([], [TITLE], tag + "-open"); time.sleep(2); dump(tag + "-detail")
    # overflow -> Duplicate (bug step is saving the copy)
    if not try_tap([], ["Duplicate", "Copy"], tag + "-duplicate"):
        tap_any(["more", "overflow"], ["More options", "More"], tag + "-overflow")
        time.sleep(1.5); dump(tag + "-menu")
        tap_any([], ["Duplicate", "Copy"], tag + "-duplicate2")
    time.sleep(2); dump(tag + "-copy-form")
    # move copy date if a date field is offered (second route: save as-is)
    if not second:
        if try_tap([], ["Start"], tag + "-copy-start"):
            time.sleep(1.5); dump(tag + "-copy-picker")
            try_tap([], ["OK", "Done", "Set"], tag + "-copy-picker-done"); time.sleep(1)
    save(tag + "-copy-save")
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
