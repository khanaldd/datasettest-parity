#!/usr/bin/env python3
"""kashcal-292 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 13-14.
Bug: move event cal1->cal2 in same save as title/note edit drops edits.
Right: cal2 + Room 2 / edited note. Seed cal1+cal2 empty; event in-app.
KashCal direct CalDAV (no DAVx5)."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, dav, hrefs
from teamB_common import kashcal_setup, kashcal_open_event

PORT, PKG = 12505, "org.onekash.kashcal"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
CALS = ("parity292-cal1", "parity292-cal2")

def cal_path(name):
    return f"/remote.php/dav/calendars/{USER}/{name}/"

def seed():
    c = nc_client(PORT); enable_app(c, "calendar")
    for name in CALS:
        body = (b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
                b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
                b"<d:displayname>" + name.encode() + b"</d:displayname>"
                b"<c:supported-calendar-component-set>"
                b'<c:comp name="VEVENT"/></c:supported-calendar-component-set>'
                b"</d:prop></d:set></c:mkcalendar>")
        print("mkcalendar", name,
              dav(c, "MKCALENDAR", cal_path(name), body)[0], flush=True)
        code, txt = dav(c, "PROPFIND", cal_path(name), depth=1,
                        body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                             b"<d:prop><d:getetag/></d:prop></d:propfind>")
        for h in hrefs(txt):
            if h.endswith(".ics"):
                print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    return get()

def get():
    c = nc_client(PORT); out = {}
    for name in CALS:
        events = []
        code, txt = dav(c, "PROPFIND", cal_path(name), depth=1,
                        body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                             b"<d:prop><d:getetag/></d:prop></d:propfind>")
        for h in hrefs(txt):
            if h.endswith(".ics"):
                code2, ics = c.req("GET", h)
                e = {}
                for f in ("UID", "SUMMARY", "DESCRIPTION", "DTSTART"):
                    m = re.search(rf"^{f}[^:]*:(.+)$", ics, re.M)
                    e[f] = m.group(1).strip() if m else None
                events.append(e)
        out[name] = events
    print("kashcal292 raw", out, flush=True)
    cal2 = out.get(CALS[1]) or []
    if not cal2:
        return {"SUMMARY": None}
    summ = cal2[0].get("SUMMARY")
    return {"SUMMARY": f"{summ} (in cal2)"}

def choose_calendar(tag, name):
    if try_tap([], ["Calendar"], tag + "-cal-open"):
        time.sleep(2); dump(tag + "-cal-list")
        tap_any([], [name], tag + "-cal-pick"); time.sleep(1.5)
        dump(tag + "-cal-picked")

def do_task(tag, second=False):
    tap_any(["add", "fab", "create"],
            ["New event", "Create event", "+", "Add"], tag + "-add")
    time.sleep(2); dump(tag + "-form")
    set_field(["title", "summary"], ["Title", "Event title"], "Room 1",
              tag + "-title")
    try:
        set_field(["note", "description"], ["Note", "Description", "Notes"],
                  "Old note 292", tag + "-note")
    except Exception as e:
        print("note miss", e, flush=True)
    set_field(["title", "summary"], ["Title", "Event title"], "Room 1",
              tag + "-title2"); hide_kb()
    choose_calendar(tag + "-create", CALS[0])
    dump(tag + "-before-save-create")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save-create")
    time.sleep(5); dump(tag + "-after-save-create")
    print(tag, "created state", get(), flush=True)
    kashcal_open_event(tag, "Room 1"); time.sleep(2)
    dump(tag + "-event-open")
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2)
    dump(tag + "-edit-form")
    if second:  # alt order: retitle first, then move, same save
        set_field(["title", "summary"], ["Title", "Event title"], "Room 2",
                  tag + "-retitle")
        choose_calendar(tag + "-move", CALS[1])
    else:
        choose_calendar(tag + "-move", CALS[1])
        set_field(["title", "summary"], ["Title", "Event title"], "Room 2",
                  tag + "-retitle")
    try:
        set_field(["note", "description"], ["Note", "Description", "Notes"],
                  "Edited note 292", tag + "-note2")
    except Exception as e:
        print("note2 miss", e, flush=True)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")  # BUG STEP
    time.sleep(6); dump(tag + "-after-save")
    for i in range(6):
        state = get(); print("poll", i, state, flush=True)
        if state.get(CALS[1]):
            break
        time.sleep(10)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    kashcal_setup(tag, APP_URL + "/remote.php/dav")
    time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
