#!/usr/bin/env python3
"""kashcal-363 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 14.
Bug: duplicated event loses tag (CATEGORIES). Right: copy carries tag.
Seed empty calendar; tagged event built in-app. Direct CalDAV.
Gate: original must show CATEGORIES on NC before duplicate counts."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, dav, hrefs
from teamB_common import kashcal_setup, kashcal_open_event

PORT, PKG = 12506, "org.onekash.kashcal"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
CAL, TITLE, TAG = "parity363", "Parity tagged 363", "paritytag"

def cal_path():
    return f"/remote.php/dav/calendars/{USER}/{CAL}/"

def seed():
    c = nc_client(PORT); enable_app(c, "calendar")
    body = (b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
            b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
            b"<d:displayname>" + CAL.encode() + b"</d:displayname>"
            b"<c:supported-calendar-component-set>"
            b'<c:comp name="VEVENT"/></c:supported-calendar-component-set>'
            b"</d:prop></d:set></c:mkcalendar>")
    print("mkcalendar", dav(c, "MKCALENDAR", cal_path(), body)[0], flush=True)
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    return get()

def get():
    c = nc_client(PORT); events = []
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            code2, ics = c.req("GET", h)
            e = {}
            for f in ("UID", "SUMMARY", "DESCRIPTION", "LOCATION",
                      "CATEGORIES", "DTSTART"):
                m = re.search(rf"^{f}[^:]*:(.+)$", ics, re.M)
                e[f] = m.group(1).strip() if m else None
            events.append(e)
    print("kashcal363 raw events", events, flush=True)
    if len(events) < 2:
        return {"CATEGORIES": None}
    # duplicate = event whose UID differs / second event; tag check
    cats = [e.get("CATEGORIES") for e in events]
    if all(c and TAG in c for c in cats):
        return {"CATEGORIES": "original tag on duplicate"}
    if any(c and TAG in c for c in cats):
        return {"CATEGORIES": "absent on duplicate"}
    return {"CATEGORIES": "absent everywhere"}

def do_task(tag, second=False):
    tap_any(["add", "fab", "create"],
            ["New event", "Create event", "+", "Add"], tag + "-add")
    time.sleep(2); dump(tag + "-form")
    set_field(["title", "summary"], ["Title", "Event title"], TITLE,
              tag + "-title")
    for rids, labels, val, name in [
            (["location"], ["Location"], "Harbour office", "loc")]:
        try:
            set_field(rids, labels, val, tag + "-" + name)
        except Exception as e:
            print(name, "miss", e, flush=True)
    set_field(["title", "summary"], ["Title", "Event title"], TITLE,
              tag + "-title2"); hide_kb()
    hide_kb(); swipe("up", tag + "-form-scroll"); time.sleep(1.5)
    dump(tag + "-form-scrolled")
    if try_tap([], ["New tag", "Tag", "Tags", "Category", "Categories"], tag + "-tag-open"):
        time.sleep(2); dump(tag + "-tag-form")
        try:
            set_field(["tag", "categor"], ["New tag", "Tag", "Tags", "Category"], TAG,
                      tag + "-tag")
            adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1)
        except Exception as e:
            print("tag field miss", e, flush=True)
        dump(tag + "-tag-set")
    if try_tap([], ["Start", "Date", "Starts"], tag + "-date-open"):
        time.sleep(2); dump(tag + "-date-picker")
        try_tap([], ["15"], tag + "-date-15")
        dump(tag + "-before-save-date")
        try_tap([], ["OK", "Done", "Set"], tag + "-date-ok"); time.sleep(1.5)
        dump(tag + "-after-save-date")
    if try_tap([], ["Calendar"], tag + "-cal-open"):
        time.sleep(2); dump(tag + "-cal-list")
        try_tap([], [CAL], tag + "-cal-pick"); time.sleep(1)
    dump(tag + "-before-save-create")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save-create")
    time.sleep(5); dump(tag + "-after-save-create")
    orig = get(); print(tag, "original state (CATEGORIES gate)", orig,
                        flush=True)
    kashcal_open_event(tag, TITLE); time.sleep(2); dump(tag + "-event-open")
    dump(tag + "-before-save-duplicate")
    if second:
        swipe("up", tag + "-second-scroll"); time.sleep(1.5)
        if not try_tap([], ["Duplicate", "Copy"], tag + "-duplicate"):
            tap_any(["more", "menu", "overflow"], ["More options"],
                    tag + "-menu"); time.sleep(1.5); dump(tag + "-menu-open")
            tap_any([], ["Duplicate", "Copy"], tag + "-duplicate2")
    else:
        if not try_tap([], ["Duplicate", "Copy"], tag + "-duplicate"):
            tap_any(["more", "menu", "overflow"], ["More options"],
                    tag + "-menu"); time.sleep(1.5); dump(tag + "-menu-open")
            tap_any([], ["Duplicate", "Copy"], tag + "-duplicate2")
    time.sleep(3); dump(tag + "-after-save-duplicate")  # BUG STEP above
    # copy edit form may open directly; move copy to day 20 then save
    dump(tag + "-copy-form")
    if try_tap([], ["Start", "Date", "Starts"], tag + "-copy-date-open"):
        time.sleep(2); dump(tag + "-copy-date-picker")
        try_tap([], ["20"], tag + "-copy-date-20")
        dump(tag + "-before-save-copydate")
        try_tap([], ["OK", "Done", "Set"], tag + "-copy-date-ok")
        time.sleep(1.5); dump(tag + "-after-save-copydate")
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-copy-save")
    time.sleep(6); dump(tag + "-after-save")
    swipe("down", tag + "-refresh"); time.sleep(3)
    for i in range(12):
        state = get(); print("poll", i, state, flush=True)
        if state.get("CATEGORIES"):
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
