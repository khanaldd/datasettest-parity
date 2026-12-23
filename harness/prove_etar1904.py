#!/usr/bin/env python3
"""etar-1904 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 10-12.
Create 'Dentist' chosen-date 10:00-11:00 via date picker (DAVx5 sync):
buggy DTSTART = chosen-1day, fixed/website = chosen. TZ pinned NY."""
import os, sys, time, datetime, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, ics_field)
from davx5_common import setup_davx5, davx5_sync

PORT = 12804
APP_URL = f"http://10.0.2.2:{PORT}"
CHOSEN = datetime.date(2026, 8, 20)  # fixed future date, explore-lock picker

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    enable_app(c, "calendar")
    cu = nc_client(PORT)
    mkcalendar(cu, USER, "personal", "Personal", components="VEVENT")
    delete_matching(cu, USER, ["personal"], "Dentist")
    return get()

def get():
    cu = nc_client(PORT)
    evs = [{"href": h, "DTSTART": ics_field(t, "DTSTART"),
            "SUMMARY": ics_field(t, "SUMMARY")}
           for cal, h, t in all_ics(cu, USER, ["personal"]) if "Dentist" in t]
    print("dentist events raw", evs, "chosen", CHOSEN, flush=True)
    if not evs:
        return {"DTSTART_date": None}
    raw = evs[-1]["DTSTART"] or ""
    m = re.search(r"(\d{4})(\d{2})(\d{2})", raw)
    return {"DTSTART_date": f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else raw}

def companion(tag):
    adb("shell", "setprop", "persist.sys.timezone", "America/New_York")
    setup_davx5(tag, APP_URL + "/remote.php/dav", collections=["Personal"])

def sync(tag):
    davx5_sync(tag)

def do_task(tag, second=False):
    sync(tag + "-pre")
    launch("ws.xsoh.etar", tag + "-app2")
    tap_any(["fab", "add"], ["New event", "Create", "+"], tag + "-new")
    time.sleep(2); dump(tag + "-editor")
    set_field(["title"], ["Title", "Event name"], "Dentist", tag + "-title")
    # start date field -> picker -> chosen day (BUG STEP)
    tap_rid("start_date", tag + "-start-date")
    time.sleep(2); dump(tag + "-picker")
    # Dec 2026 -> Aug 2026: previous month x4 (51315849438)
    for i in range(4):
        tap_rid("month_navigation_previous", f"{tag}-prev-month{i}")
        time.sleep(1)
    dump(tag + "-picker-aug")
    tap_any([], [str(CHOSEN.day)], tag + "-pick-day"); time.sleep(1)
    dump(tag + "-before-save")
    tap_any([], ["OK", "Done", "Save"], tag + "-picker-ok")
    time.sleep(2); dump(tag + "-editor2")
    # times 10:00-11:00 (explore-lock time picker labels)
    for lab, name in [("10:00", "start-time"), ("11:00", "end-time")]:
        try_tap([], [lab], tag + "-" + name); time.sleep(1)
        try_tap([], ["OK"], tag + "-" + name + "-ok")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    sync(tag + "-post")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    companion(tag)
    pkg = install_discover(apk, tag, "ws.xsoh.etar")
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg,
            f"android.permission.{perm}")
    adb("shell", "settings", "put", "global", "time_zone",
        "America/New_York")
    adb("shell", "service", "call", "alarm", "3", "s16",
        "America/New_York")
    launch(pkg, tag); time.sleep(3); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
