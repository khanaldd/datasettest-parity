#!/usr/bin/env python3
"""jtx-1583 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 24-30.
Bug: duplicated child task loses RELATED-TO parent link.
Right: copy RELATED-TO parent UID + edited description/due.
Seed empty VTODO collection; parent/child built in-app. DAVx5 companion.
Gate: website duplicate route unverified in pack (website script raises)."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, dav, hrefs
from davx5_common import setup_davx5, davx5_sync

PORT, PKG = 12503, "at.techbee.jtx"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
COLL = "parity1583"
PARENT, CHILD, COPY_DESC = "Parity umbrella", "Parity child 1583", "Copy edited 1583"

def cal_path():
    return f"/remote.php/dav/calendars/{USER}/{COLL}/"

def seed():
    c = nc_client(PORT); enable_app(c, "tasks")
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
    c = nc_client(PORT); tasks = []
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            code2, ics = c.req("GET", h)
            t = {}
            for f in ("UID", "SUMMARY", "DESCRIPTION", "DUE", "RELATED-TO",
                      "PRIORITY", "CATEGORIES"):
                m = re.search(rf"^{f}[^:]*:(.+)$", ics, re.M)
                t[f] = m.group(1).strip() if m else None
            tasks.append(t)
    print("raw tasks", tasks, flush=True)
    parent = next((x for x in tasks if x.get("SUMMARY") == PARENT), None)
    copies = [x for x in tasks if x.get("DESCRIPTION") == COPY_DESC]
    if not copies:
        return {"copy_related_to": None, "copy_description": None}
    x = copies[-1]
    rel = x.get("RELATED-TO")
    kind = "parent" if rel and parent and rel == parent.get("UID") else \
        "absent" if not rel else f"other:{rel}"
    return {"copy_related_to": kind, "copy_description": COPY_DESC}

def pick_day(tag, day):
    if try_tap([], ["Due", "Due date", "Date"], tag + "-due-open"):
        time.sleep(2); dump(tag + "-due-picker")
        try_tap([], [day], tag + "-due-day")
        dump(tag + "-before-save-due")
        try_tap([], ["OK", "Done", "Set"], tag + "-due-ok"); time.sleep(1.5)
        dump(tag + "-after-save-due")

def create_task(tag, title, desc, day, parent=None):
    adb("shell", "input", "tap", "955", "2225"); time.sleep(3)
    r = dump(tag + "-form"); print("JTX FORM", texts(r), flush=True)
    if try_tap([], ["Local"], tag + "-coll-field"):
        time.sleep(2); r = dump(tag + "-coll-picker")
        print("JTX COLL PICKER", texts(r), flush=True)
        try_tap([], [COLL], tag + "-coll-pick"); time.sleep(2)
        dump(tag + "-coll-picked")
    adb("shell", "input", "tap", "540", "850"); time.sleep(1); clear_field(); type_value(title); hide_kb(); dump(tag + "-title-typed")
    try:
        set_field(["description"], ["Description"], desc, tag + "-desc")
    except Exception as e:
        print("desc miss", e, flush=True)
    pick_day(tag, day)
    if try_tap([], ["Priority"], tag + "-prio-open"):
        time.sleep(1.5); dump(tag + "-prio-list")
        try_tap([], ["High", "1"], tag + "-prio-pick"); time.sleep(1)
    try:
        set_field(["categor"], ["Categories", "Category"], "parity",
                  tag + "-cat")
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1)
    except Exception as e:
        print("category miss", e, flush=True)
    if parent:
        if try_tap([], ["Parent", "Link", "Subtask of", "Related"],
                   tag + "-parent-open"):
            time.sleep(2); dump(tag + "-parent-list")
            tap_any([], [parent], tag + "-parent-pick"); time.sleep(1.5)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def sync(tag):
    if try_tap([], ["Sync", "Refresh"], tag + "-sync"):
        time.sleep(6)
    dump(tag + "-synced")

def do_task(tag, second=False):
    try_tap([], ["Tasks"], tag + "-tasks-tab"); time.sleep(3)
    dump(tag + "-tasks")
    create_task(tag + "-parent", PARENT, "Umbrella description", "15")
    create_task(tag + "-child", CHILD, "Child description", "16",
                parent=PARENT)
    sync(tag + "-post-create")
    tap_any([], [CHILD], tag + "-open-child"); time.sleep(2)
    dump(tag + "-child-open")
    dump(tag + "-before-save-duplicate")
    if second:
        back(); time.sleep(1)
        long_press_text(CHILD, tag + "-child-longpress")
        tap_any([], ["Duplicate", "Copy"], tag + "-duplicate")
    else:
        if not try_tap([], ["Duplicate", "Copy"], tag + "-duplicate"):
            tap_any(["more", "menu", "overflow"], ["More options"],
                    tag + "-menu"); time.sleep(1.5); dump(tag + "-menu-open")
            tap_any([], ["Duplicate", "Copy"], tag + "-duplicate2")
    time.sleep(3); dump(tag + "-after-save-duplicate")  # BUG STEP above
    # open the copy (second CHILD row / copy title) and edit it
    tap_any([], [CHILD], tag + "-open-copy"); time.sleep(2)
    dump(tag + "-copy-open")
    tap_any(["edit"], ["Edit"], tag + "-copy-edit"); time.sleep(2)
    dump(tag + "-copy-form")
    set_field(["description"], ["Description"], COPY_DESC, tag + "-copy-desc")
    pick_day(tag + "-copy", "20")
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-copy-save")
    time.sleep(4); dump(tag + "-after-save")
    sync(tag + "-post-copy")
    for i in range(6):
        state = get(); print("poll", i, state, flush=True)
        if state.get("copy_description"):
            break
        time.sleep(10)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    setup_davx5(tag, APP_URL + "/remote.php/dav", collections=[COLL])
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
