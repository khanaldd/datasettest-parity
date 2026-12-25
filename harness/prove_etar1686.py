#!/usr/bin/env python3
"""etar-1686 attempt (CONTINUE-3C, NOT PROVEN). Yearly all-day event
created in OFFLINE calendar; edit + change-all + save. Buggy: calendar
selector defaults online, save publishes to server (preserved=False).
Fixed: stays offline, no server event (preserved=True)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, put_ics)
from davx5_common import setup_davx5, davx5_sync

PORT, PKG = 13032, "ws.xsoh.etar"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE = "Parity yearly 1686"

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    enable_app(c, "calendar")
    cu = nc_client(PORT)
    mkcalendar(cu, USER, "personal", "Personal", components="VEVENT")
    delete_matching(cu, USER, ["personal"], TITLE)
    return get()

def get():
    cu = nc_client(PORT)
    evs = [(cal, h) for cal, h, t in all_ics(cu, USER, ["personal"])
           if TITLE in t]
    print("etar1686 server events", evs, flush=True)
    return {"calendar_preserved": not evs}

def seed_web():
    """Website arm seed: same yearly all-day event in Personal."""
    seed()
    cu = nc_client(PORT)
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//EN\r\n"
           "BEGIN:VEVENT\r\nUID:parity1686\r\nDTSTAMP:20260101T000000Z\r\n"
           "DTSTART;VALUE=DATE:20260820\r\nDTEND;VALUE=DATE:20260821\r\n"
           "RRULE:FREQ=YEARLY\r\nSUMMARY:" + TITLE + "\r\n"
           "END:VEVENT\r\nEND:VCALENDAR\r\n")
    put_ics(cu, USER, "personal", "parity1686", ics)
    return {"calendar_preserved": True}

def get_web():
    cu = nc_client(PORT)
    evs = [(cal, h) for cal, h, t in all_ics(cu, USER, ["personal"])
           if TITLE in t]
    print("etar1686 web events", evs, flush=True)
    return {"calendar_preserved": bool(evs)}

def _menu(tag):
    tap_any(["more", "menu"], ["More options", "More"], tag + "-menu")
    time.sleep(2); dump(tag + "-menu-open")

def ensure_offline_calendar(tag):
    """Explore-lock: Etar calendar list / settings add offline cal."""
    r = dump(tag + "-home"); print("ETAR HOME", texts(r), flush=True)
    if try_tap([], ["Deny"], tag + "-deny-bg"):
        time.sleep(2); dump(tag + "-home-after-deny")
    # drawer / calendars entry
    if try_tap([], ["Navigate up"], tag + "-drawer"):
        time.sleep(2); r = dump(tag + "-drawer-open")
        print("DRAWER UI", texts(r), flush=True)
    if try_tap([], ["Calendars", "Manage calendars", "Settings"],
               tag + "-cals"):
        time.sleep(2); dump(tag + "-cal-list")
    else:
        dump(tag + "-cals-miss")
    r = dump(tag + "-cal-probe"); print("CAL UI", texts(r), flush=True)
    if exact_nodes(r, "Parity Offline"):
        print("offline calendar exists", flush=True)
        return
    if exact_nodes(r, "Add offline calendar"):
        try_tap([], ["Add offline calendar"], tag + "-add-offline2")
        time.sleep(2); r = dump(tag + "-offline-form2")
        print("OFFLINE FORM", texts(r), flush=True)
        eds = [n for n in nodes(r)
               if "offline_calendar_name" in n.get("resource-id", "")]
        if eds:
            tap_node(eds[0]); time.sleep(1)
            type_value("Parity Offline"); hide_kb()
        dump(tag + "-before-save-cal2")
        try_tap([], ["ADD CALENDAR", "Save", "OK", "Create", "Done"],
                tag + "-save-cal2")
        time.sleep(3); dump(tag + "-after-save-cal2")
        return
    # add via FAB / menu
    if not try_tap(["fab", "add"], ["Add calendar", "New calendar", "+",
                                    "Add offline calendar"],
                   tag + "-add-cal"):
        if try_tap([], ["More options"], tag + "-menu2"):
            time.sleep(2); r = dump(tag + "-menu2-open")
            print("MENU2 UI", texts(r), flush=True)
            try_tap([], ["Add offline calendar", "Add calendar",
                         "New offline calendar", "Settings"],
                    tag + "-add-offline")
    time.sleep(2); dump(tag + "-add-cal-form")
    try_tap([], ["Offline calendar", "Offline", "Local calendar",
                 "Local"], tag + "-pick-offline")
    time.sleep(2); dump(tag + "-offline-form")
    try:
        set_field(["name", "title"], ["Name", "Calendar name"],
                  "Parity Offline", tag + "-cal-name")
    except Exception as e:
        print("cal name miss", e, flush=True)
    dump(tag + "-before-save-cal")
    try_tap([], ["Save", "OK", "Create", "Done"], tag + "-save-cal")
    time.sleep(3); dump(tag + "-after-save-cal")

def do_task(tag, second=False):
    ensure_offline_calendar(tag + "-setup")
    launch(PKG, tag + "-app2"); time.sleep(3); dump(tag + "-home2")
    if not try_tap(["fab", "add", "create_event"],
                   ["New event", "Create", "+"], tag + "-new"):
        adb("shell", "input", "tap", "950", "2200"); time.sleep(2)
        r = dump(tag + "-new-coord")
        print("NEW COORD UI", texts(r), flush=True)
    time.sleep(2); dump(tag + "-editor")
    set_field(["title"], ["Title", "Event name"], TITLE, tag + "-title")
    hide_kb()
    # calendar selector -> offline
    if try_tap([], ["Personal", "Calendar"], tag + "-cal-selector"):
        time.sleep(2); r = dump(tag + "-cal-choices")
        print("CAL CHOICES", texts(r), flush=True)
        try_tap([], ["Parity Offline", "Offline"], tag + "-pick-offline2")
        time.sleep(2); dump(tag + "-cal-picked")
    try_tap([], ["All day event", "All day", "All-day"], tag + "-allday")
    time.sleep(1); dump(tag + "-allday-set")
    if try_tap([], ["Does not repeat", "Repeat", "Recurrence"],
               tag + "-repeat"):
        time.sleep(2); r = dump(tag + "-repeat-choices")
        print("REPEAT CHOICES", texts(r), flush=True)
        if not try_tap([], ["REPEAT YEARLY", "Yearly", "Every year"],
                       tag + "-yearly"):
            # spinner showing current frequency
            try_tap(["spinner_item"], ["REPEAT WEEKLY", "REPEAT DAILY",
                    "REPEAT MONTHLY"], tag + "-repeat-spinner")
            time.sleep(2); r = dump(tag + "-repeat-spinner-open")
            print("REPEAT SPINNER", texts(r), flush=True)
            try_tap([], ["REPEAT YEARLY", "Yearly"], tag + "-yearly2")
        time.sleep(1); dump(tag + "-repeat-set")
        try_tap([], ["OK", "Done"], tag + "-repeat-ok")
    dump(tag + "-before-save-create")
    tap_any(["save", "done", "action_done"], ["DONE", "Save", "Done"], tag + "-save-create")
    time.sleep(3); dump(tag + "-after-save-create")
    print("server after create", get(), flush=True)
    # open event, edit, change all, save (BUG STEP = save)
    if not try_tap([], [TITLE], tag + "-open-event"):
        # switch to Agenda via drawer, then tap event
        try_tap([], ["Navigate up"], tag + "-drawer2"); time.sleep(2)
        r = dump(tag + "-drawer2-open")
        print("DRAWER2", texts(r), flush=True)
        try_tap([], ["Agenda"], tag + "-agenda"); time.sleep(3)
        r = dump(tag + "-agenda-open")
        print("AGENDA UI", texts(r), flush=True)
        if not try_tap([], [TITLE], tag + "-open-event2"):
            # search fallback
            try_tap([], ["More options"], tag + "-menu3"); time.sleep(2)
            try_tap([], ["Search"], tag + "-search"); time.sleep(2)
            r = dump(tag + "-search-open")
            print("SEARCH UI", texts(r), flush=True)
            try:
                set_field(["search", "query"], ["Search"], TITLE,
                          tag + "-search-q")
            except Exception as e:
                print("search q miss", e, flush=True)
            time.sleep(3); r = dump(tag + "-search-results")
            print("SEARCH RESULTS", texts(r), flush=True)
            if not try_tap([], [TITLE], tag + "-open-event3"):
                raise RuntimeError(
                    "etar gate: created event not tappable in view")
    time.sleep(2); dump(tag + "-event-view")
    tap_any(["edit"], ["Edit"], tag + "-edit")
    time.sleep(2); dump(tag + "-edit-dialog")
    try_tap([], ["Change all events in this series",
                 "All events", "Change all events"], tag + "-change-all")
    time.sleep(2); dump(tag + "-editor2")
    if second:
        # second route: also tweak title before save
        try:
            set_field(["title"], ["Title"], TITLE + " edited",
                      tag + "-title2")
        except Exception as e:
            print("title2 miss", e, flush=True)
    dump(tag + "-before-save")
    tap_any(["save", "done", "action_done"], ["DONE", "Save", "Done"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    davx5_sync(tag + "-post")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    comp = os.environ.get("COMPANION_APK", "")
    if comp and not os.path.exists(comp):
        comp = ""
    if comp:
        install_discover(comp, tag + "-davx5", "at.bitfire.davdroid")
        launch("at.bitfire.davdroid", tag + "-davx5")
        setup_davx5(tag + "-davx5", APP_URL + "/remote.php/dav",
                    collections=["Personal"])
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    launch(pkg, tag); time.sleep(3); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get()
    # second route title differs; preserved check uses TITLE prefix in
    # get() via substring, edited title still contains TITLE.
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
