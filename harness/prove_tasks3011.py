#!/usr/bin/env python3
"""tasks-3011 prove. Bug: Tasks.org via DAVx5, new tag on task WITHOUT
description does not propagate CATEGORIES to Nextcloud; with description
it does. Fixed 15.7.3 both propagate. Seed empty VTODO list parity3011.
Step=one agent action incl DAVx5 login."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, dav, hrefs
from teamB_common import davx5_setup

PORT, PKG = 12981, "org.tasks"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
COLL = "parity3011"
T1, T2 = "Parity tag task one", "Parity tag task two"
TAG1, TAG2 = "paritytag", "paritytagtwo"

def cal_path():
    return f"/remote.php/dav/calendars/{USER}/{COLL}/"

def seed():
    c = nc_client(PORT)
    print("enable tasks", enable_app(c, "tasks"), flush=True)
    body = (b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
            b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
            b"<d:displayname>" + COLL.encode() + b"</d:displayname>"
            b"<c:supported-calendar-component-set>"
            b'<c:comp name="VTODO"/></c:supported-calendar-component-set>'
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
    c = nc_client(PORT); cats = {}
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            code2, ics = c.req("GET", h)
            m = re.search(r"^SUMMARY[^:]*:(.+)$", ics, re.M)
            k = re.search(r"^CATEGORIES[^:]*:(.+)$", ics, re.M)
            d = re.search(r"^DESCRIPTION[^:]*:(.+)$", ics, re.M)
            print("ics", h, "summary", m.group(1).strip() if m else None,
                  "cats", k.group(1).strip() if k else None,
                  "desc", d.group(1).strip() if d else None, flush=True)
            if m:
                cats[m.group(1).strip()] = k.group(1).strip() if k else None
    return {"task1_categories": cats.get(T1),
            "task2_categories": cats.get(T2)}

def sync(tag):
    # DAVx5 sync via its UI (proven helper path in davx5_common)
    from davx5_common import davx5_sync
    davx5_sync(tag)
    launch(PKG, tag + "-relaunch"); time.sleep(2)
    dump(tag + "-synced")

def create_task(tag, title, desc, new_tag, second=False):
    # actions: tap add, type title, [type description], tap tags,
    # type new tag, confirm tag, save
    r = dump(tag + "-list"); print("TASKS LIST", texts(r), flush=True)
    if not try_tap([], ["Add task", "New task", "Create task", "+"],
                   tag + "-add"):
        # FAB bottom-right
        adb("shell", "input", "tap", "955", "2225"); time.sleep(2)
    r = dump(tag + "-form"); print("TASKS FORM", texts(r), flush=True)
    # title field: first EditText / Title label
    try:
        set_field(["title", "name"], ["Title", "Task name", "Name"],
                  title, tag + "-title")
    except Exception as e:
        print("title field miss, type into focused", e, flush=True)
        type_value(title)
    hide_kb(); r = dump(tag + "-title-typed")
    print("TASKS TITLE", texts(r), flush=True)
    if desc:
        try:
            set_field(["description", "notes"],
                      ["Description", "Notes", "Add description"],
                      desc, tag + "-desc")
            hide_kb()
        except Exception as e:
            print("desc miss", e, flush=True)
            r = dump(tag + "-desc-miss"); print("DESC UI", texts(r), flush=True)
    # tags row
    r = dump(tag + "-pretag"); print("TASKS PRETAG", texts(r), flush=True)
    if not try_tap(["tag", "tags", "categor"],
                   ["Tags", "Tag", "Categories", "Add tag", "Labels"],
                   tag + "-tags-open"):
        swipe("up", tag + "-form-scroll")
        r = dump(tag + "-pretag2"); print("TASKS PRETAG2", texts(r), flush=True)
        try_tap(["tag", "tags", "categor"],
                ["Tags", "Tag", "Categories", "Add tag", "Labels"],
                tag + "-tags-open2")
    time.sleep(2); r = dump(tag + "-tags")
    print("TASKS TAGS", texts(r), flush=True)
    # new tag input: type + enter/confirm
    try:
        set_field(["tag", "new_tag", "name"],
                  ["New tag", "Tag name", "Add tag", "Tags", "Name"],
                  new_tag, tag + "-newtag")
    except Exception as e:
        print("newtag field miss, type focused", e, flush=True)
        type_value(new_tag)
    r = dump(tag + "-tag-typed"); print("TASKS TAG TYPED", texts(r), flush=True)
    if second:
        # second route: confirm via keyboard enter instead of button
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1.5)
    else:
        if not try_tap([], ["Create", "Add", "OK", "Done", "Save", "+"],
                       tag + "-tag-confirm"):
            adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1.5)
    hide_kb(); r = dump(tag + "-tag-done")
    print("TASKS TAG DONE", texts(r), flush=True)
    # back to form if tag picker is separate screen
    if not exact_nodes(r, title):
        back(); time.sleep(2); r = dump(tag + "-back-form")
        print("TASKS BACK FORM", texts(r), flush=True)
    dump(tag + "-before-save")
    if not try_tap(["save", "done"], ["Save", "Done", "Create task"],
                   tag + "-save"):
        # checkmark top-right / FAB
        adb("shell", "input", "tap", "984", "212"); time.sleep(2)
    time.sleep(3); r = dump(tag + "-after-save")
    print("TASKS AFTER SAVE", texts(r), flush=True)

def do_task(tag, second=False):
    r = dump(tag + "-ready"); print("TASKS READY", texts(r), flush=True)
    # onboarding / account picker: choose DAVx5 list if presented
    for lab in [COLL, "parity", "DAVx5", "CalDAV", "Get started",
                "Continue", "Next", "Skip", "Not now"]:
        rr = dump(tag + "-onboard-probe")
        if exact_nodes(rr, lab) and lab in (COLL,):
            try_tap([], [lab], tag + "-pick-list"); time.sleep(2); break
    create_task(tag + "-t1", T1, None, TAG1, second=second)
    create_task(tag + "-t2", T2, "Parity description two", TAG2,
                second=second)
    sync(tag + "-sync")
    for i in range(6):
        state = get(); print("poll", i, state, flush=True)
        if state.get("task2_categories"):
            break
        time.sleep(5); sync(f"{tag}-poll-sync{i}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "WRITE_CONTACTS", "POST_NOTIFICATIONS", "GET_ACCOUNTS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    comp = os.environ.get("COMPANION_APK", "")
    if comp and not os.path.exists(comp):
        comp = ""
    if not comp:
        raise RuntimeError("companion gate: COMPANION_APK=DAVx5")
    install_discover(comp, tag + "-davx5", "at.bitfire.davdroid")
    launch("at.bitfire.davdroid", tag + "-davx5")
    davx5_setup(tag + "-davx5", APP_URL + "/remote.php/dav",
                collections=(COLL,))
    launch(pkg, tag); time.sleep(3); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(2)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
