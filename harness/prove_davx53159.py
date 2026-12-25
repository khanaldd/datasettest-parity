#!/usr/bin/env python3
"""davx5-3159: DAVx5 4.5.22-ose PUTs America/Costa_Rica event +1h
(19:00-20:00 instead of entered 18:00-19:00); 4.5.23-ose + NC Calendar
web store 18:00-19:00. Editor companion = Etar 1.0.50 (reporter verified
Etar and Fossify, same result). Device TZ pinned America/Costa_Rica.
Report date 2026-12-19 is past at prove time, so same month-day shape
moved to 2027-01-19 (Costa Rica UTC-6 year-round; VTIMEZONE mechanism
is the post-1992 historical transition, date-independent).
Check: CalDAV .ics DTSTART/DTEND normalized to Costa_Rica wall time."""
import os, sys, time, datetime, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, occ)
from davx5_common import setup_davx5, davx5_sync

PORT = 13159
APP_URL = f"http://10.0.2.2:{PORT}"
CHOSEN = datetime.date(2027, 1, 19)
TITLE = "Etar to Davx5"

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    enable_app(c, "calendar")
    occ(PORT, "user:setting", USER, "core", "timezone",
        "America/Costa_Rica")
    cu = nc_client(PORT)
    mkcalendar(cu, USER, "personal", "Personal", components="VEVENT")
    delete_matching(cu, USER, ["personal"], TITLE)
    return get()

def _wall(txt, field):
    # explore 51771406058: VTIMEZONE STANDARD DTSTART:1991... matched first
    vevent = re.search(r"BEGIN:VEVENT(.*?)END:VEVENT", txt or "", re.S)
    txt = vevent.group(1) if vevent else (txt or "")
    m = re.search(rf"^{field}([^:\r\n]*):([0-9T]+)(Z?)\s*$", txt, re.M)
    if not m:
        return None
    params, val, z = m.group(1), m.group(2), m.group(3)
    dt = datetime.datetime.strptime(val, "%Y%m%dT%H%M%S")
    if z:  # UTC -> Costa Rica wall (UTC-6, no DST)
        dt -= datetime.timedelta(hours=6)
    elif "TZID=America/Costa_Rica" not in params and "TZID" in params:
        return f"other-tz:{params}:{val}"
    return dt.strftime("%Y-%m-%dT%H:%M")

def get():
    cu = nc_client(PORT)
    evs = []
    for cal, h, t in all_ics(cu, USER, ["personal"]):
        if TITLE in t:
            evs.append({"href": h, "DTSTART_wall": _wall(t, "DTSTART"),
                        "DTEND_wall": _wall(t, "DTEND"), "ics": t[:900]})
    print("davx5 events raw", evs, flush=True)
    if not evs:
        return {"DTSTART_wall": None, "DTEND_wall": None}
    e = evs[-1]
    return {"DTSTART_wall": e["DTSTART_wall"], "DTEND_wall": e["DTEND_wall"]}

def set_tz():
    adb("shell", "setprop", "persist.sys.timezone", "America/Costa_Rica")
    adb("shell", "settings", "put", "global", "time_zone",
        "America/Costa_Rica")
    adb("shell", "service", "call", "alarm", "3", "s16",
        "America/Costa_Rica")
    adb("shell", "settings", "put", "system", "time_12_24", "24")

def _set_time_field(rid, hhmm, tag):
    """Tap Etar start/end time, set via picker text-input mode if present,
    else clock labels; verify editor shows hhmm afterwards."""
    tap_rid(rid, tag + "-tap"); time.sleep(2)
    r = dump(tag + "-picker")
    print("TIME PICKER", tag, texts(r), flush=True)
    # Material picker keyboard toggle
    toggled = try_tap([], ["Switch to text input mode",
                           "Switch to keyboard input"], tag + "-kbd")
    if toggled:
        time.sleep(1.5); r = dump(tag + "-textmode")
        print("TIME TEXTMODE", tag, texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        print("time edits", [(n.get("text"), n.get("bounds")) for n in edits],
              flush=True)
        if edits:
            tap_node(edits[0]); time.sleep(1)
            clear_field(); type_value(hhmm.replace(":", ""))
            time.sleep(1); dump(tag + "-typed")
    else:
        # clock dial: hour label then minute label (24h dial shows 18 etc.)
        h, mnt = hhmm.split(":")
        try_tap([], [str(int(h)), h], tag + "-hour"); time.sleep(1.5)
        dump(tag + "-minute-dial")
        try_tap([], [mnt, str(int(mnt))], tag + "-minute"); time.sleep(1)
    tap_any([], ["OK", "Done", "Set"], tag + "-ok"); time.sleep(2)
    r = dump(tag + "-after")
    print("EDITOR AFTER TIME", tag, texts(r), flush=True)
    return r

def do_task(tag, second=False):
    launch("ws.xsoh.etar", tag + "-app2"); time.sleep(2)
    for attempt in range(4):
        r = dump(tag + f"-etar-home{attempt}")
        print("ETAR HOME", attempt, texts(r), flush=True)
        if any("Event name" in (x[0] or "") for x in texts(r)):
            break
        tap_any(["fab", "add"], ["New event", "Create", "+"], tag + "-new")
        time.sleep(2.5)
    r = dump(tag + "-editor")
    print("EDITOR", tag, texts(r), flush=True)
    set_field(["title"], ["Title", "Event name"], TITLE, tag + "-title")
    hide_kb()
    # start date -> picker -> Jan 2027 day 19 (Dec 2026 + 1 month)
    tap_rid("start_date", tag + "-start-date"); time.sleep(2)
    r = dump(tag + "-datepicker")
    print("DATE PICKER", tag, texts(r), flush=True)
    tap_rid("month_navigation_next", tag + "-next-month"); time.sleep(1)
    dump(tag + "-picker-jan")
    tap_any([], [str(CHOSEN.day)], tag + "-pick-day"); time.sleep(1)
    tap_any([], ["OK", "Done", "Save"], tag + "-picker-ok"); time.sleep(2)
    r = dump(tag + "-editor2")
    print("EDITOR2", tag, texts(r), flush=True)
    if second:
        # alternate order: end time first, then start time
        _set_time_field("end_time", "19:00", tag + "-end-time")
        _set_time_field("start_time", "18:00", tag + "-start-time")
    else:
        _set_time_field("start_time", "18:00", tag + "-start-time")
        r = dump(tag + "-editor3")
        flat = " ".join((x[0] or "") for x in texts(r))
        if "19:00" not in flat:
            _set_time_field("end_time", "19:00", tag + "-end-time")
        else:
            print("end time already 19:00 after start edit", flush=True)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    davx5_sync(tag + "-post")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    set_tz()
    # buggy/fixed APK = DAVx5 itself; companion APK = Etar editor
    setup_davx5(tag, APP_URL + "/remote.php/dav",
                collections=["Personal"], apk_path=apk)
    etar = os.environ.get("COMPANION_APK", "")
    pkg = install_discover(etar, tag + "-etar", "ws.xsoh.etar")
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    set_tz()
    launch(pkg, tag); time.sleep(3); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get()
    for _ in range(4):
        if after.get("DTSTART_wall"):
            break
        time.sleep(5); davx5_sync(tag + "-retry"); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
