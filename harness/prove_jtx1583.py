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
from teamB_common import davx5_setup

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
        time.sleep(2); r = dump(tag + "-due-picker")
        print("JTX DUE SHEET", texts(r), flush=True)
        # Select-date sheet (51325305228): checkbox left of calendar
        # icon at ~(180,1080) enables the calendar.
        adb("shell", "input", "tap", "180", "1080"); time.sleep(2)
        r = dump(tag + "-due-calendar")
        print("JTX DUE CAL", texts(r), flush=True)
        try_tap([], [day], tag + "-due-day")
        dump(tag + "-before-save-due")
        try_tap([], ["OK", "Done", "Set"], tag + "-due-ok"); time.sleep(1.5)
        dump(tag + "-after-save-due")

def pick_collection(tag):
    r = dump(tag + "-coll0")
    print("JTX COLL0", texts(r), flush=True)
    if exact_nodes(r, COLL):
        return True
    # collection dropdown arrow ~(870,412) when Local row at top;
    # scroll to top first
    swipe("down", tag + "-coll-scrolltop"); time.sleep(1.5)
    r = dump(tag + "-coll-top")
    print("JTX COLL TOP", texts(r), flush=True)
    adb("shell", "input", "tap", "870", "412"); time.sleep(2)
    r = dump(tag + "-coll-picker")
    print("JTX COLL PICKER", texts(r), flush=True)
    if exact_nodes(r, COLL):
        tap_any([], [COLL], tag + "-coll-pick"); time.sleep(2)
        dump(tag + "-coll-picked"); return True
    return False

def ensure_jtx(tag):
    for i in range(4):
        r = dump(f"{tag}-ensure{i}")
        flat = " ".join((x[0] or "") for x in texts(r))
        if "CalDAV" in flat or "Parity DAV" in flat or "Your data" in flat:
            print("jtx: DAVx5 foreground, relaunch", flush=True)
            launch(PKG, tag + "-relaunch"); time.sleep(4)
            try_tap([], ["Tasks"], tag + "-tasks-tab"); time.sleep(2)
            continue
        return r
    return dump(tag + "-ensure-done")

def create_task(tag, title, desc, day, parent=None):
    ensure_jtx(tag)
    adb("shell", "input", "tap", "955", "2225"); time.sleep(3)
    r = dump(tag + "-form0")
    flat = " ".join((x[0] or "") for x in texts(r))
    if "CalDAV" in flat or "Summary" not in flat:
        print("jtx form miss, relaunch+retry", texts(r)[:8], flush=True)
        ensure_jtx(tag + "-retry")
        adb("shell", "input", "tap", "955", "2225"); time.sleep(3)
    r = dump(tag + "-form"); print("JTX FORM", texts(r), flush=True)
    if not pick_collection(tag):
        print("JTX COLL GATE: parity1583 not in picker", flush=True)
    # Summary box centre (label tap left Quick-add bar focused,
    # title typed there in fixed-1 51423798243)
    for attempt in range(4):
        r = dump(tag + f"-summary{attempt}")
        if exact_nodes(r, "Select date"):
            try_tap([], ["Cancel"], tag + "-sheet-cancel"); time.sleep(1.5)
            continue
        hit = exact_nodes(r, "Summary")
        if hit:
            x, y = center(hit[0])
            adb("shell", "input", "tap", "540", str(y + 20))
        else:
            adb("shell", "input", "tap", "540", "940")
        time.sleep(1)
        clear_field(); type_value(title); hide_kb()
        r = dump(tag + f"-title-typed{attempt}")
        ok = [n for n in exact_nodes(r, title)
              if "EditText" in n.get("class", "")
              and center(n)[1] > 600]
        print("title attempt", attempt, "ok", bool(ok), flush=True)
        if ok:
            break
    r = dump(tag + "-title-typed")
    print("JTX TITLE", title, texts(r)[:12], flush=True)
    try:
        set_field(["description"], ["Description"], desc, tag + "-desc")
        hide_kb()
    except Exception as e:
        print("desc miss", e, flush=True)
    pick_day(tag, day)
    try:
        set_field(["categor"], ["Categories", "Category"], "parity",
                  tag + "-cat")
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1)
        hide_kb()
    except Exception as e:
        print("category miss", e, flush=True)
    if parent:
        # scroll editor looking for parent/link section, dump each
        for i in range(4):
            r = dump(f"{tag}-parent-scroll{i}")
            print("JTX PARENT SCROLL", i, texts(r), flush=True)
            if try_tap([], ["Parent", "Link", "Subtask of", "Related",
                            "Parent task"], tag + "-parent-open"):
                time.sleep(2); r = dump(tag + "-parent-list")
                print("JTX PARENT LIST", texts(r), flush=True)
                print("JTX PARENT DIALOG", texts(r), flush=True)
                if exact_nodes(r, "Parent"):
                    tap_any([], ["Parent"], tag + "-parent-tab")
                    time.sleep(2); r = dump(tag + "-parent-tab-open")
                    print("JTX PARENT TAB", texts(r), flush=True)
                if exact_nodes(r, parent):
                    tap_any([], [parent], tag + "-parent-pick")
                    time.sleep(2); r = dump(tag + "-parent-picked")
                    print("JTX PARENT PICKED", texts(r), flush=True)
                    try_tap([], ["OK", "Done", "Link", "Save", "Confirm"],
                            tag + "-parent-confirm"); time.sleep(2)
                break
            swipe("up", f"{tag}-parent-swipe{i}"); time.sleep(1.5)
    dump(tag + "-before-save")
    # save FAB bottom-right (icon, no text)
    adb("shell", "input", "tap", "955", "2225"); time.sleep(4)
    r = dump(tag + "-after-save")
    print("JTX AFTER SAVE", title, texts(r)[:14], flush=True)
    # back to list via top-left arrow
    adb("shell", "input", "tap", "95", "212"); time.sleep(3)
    r = dump(tag + "-back-list")
    print("JTX LIST", texts(r)[:14], flush=True)

def sync(tag):
    ensure_jtx(tag)
    swipe("down", tag + "-refresh"); time.sleep(8)
    dump(tag + "-synced")

def _hits(r, title):
    return [n for n in exact_nodes(r, title)
            if "EditText" not in n.get("class", "")
            and center(n)[1] > 300]

def open_task(tag, title, nth=0):
    ensure_jtx(tag)
    r = dump(tag + "-open0")
    hits = _hits(r, title)
    if len(hits) <= nth and title == CHILD:
        # child nested under parent: open parent, tap subtask
        ph = _hits(r, PARENT)
        if not ph:
            adb("shell", "input", "tap", "540", "212"); time.sleep(2)
            clear_field(); type_value(PARENT); hide_kb(); time.sleep(3)
            r = dump(tag + "-search-parent")
            print("JTX SEARCH PARENT", texts(r), flush=True)
            ph = _hits(r, PARENT)
        if ph:
            x, y = center(ph[0])
            adb("shell", "input", "tap", str(x), str(y)); time.sleep(3)
            for i in range(4):
                r = dump(f"{tag}-parent-detail{i}")
                print("JTX PARENT DETAIL", i, texts(r), flush=True)
                hits = _hits(r, title)
                if len(hits) > nth:
                    break
                # subtask row may show description only
                sub = exact_nodes(r, "Child description")
                if sub:
                    hits = sub; break
                swipe("up", f"{tag}-pd-swipe{i}"); time.sleep(1.5)
    if len(hits) <= nth:
        raise RuntimeError(f"jtx open gate {title} hits={len(hits)} ui={texts(r)}")
    x, y = center(hits[nth])
    adb("shell", "input", "tap", str(x), str(y)); time.sleep(3)
    r = dump(tag + "-opened")
    print("JTX OPENED", title, texts(r), flush=True)
    return r

def do_task(tag, second=False):
    ensure_jtx(tag)
    try_tap([], ["Tasks"], tag + "-tasks-tab"); time.sleep(3)
    dump(tag + "-tasks")
    create_task(tag + "-parent", PARENT, "Umbrella description", "15")
    create_task(tag + "-child", CHILD, "Child description", "16",
                parent=PARENT)
    sync(tag + "-post-create")
    print("post-create server", get(), flush=True)
    open_task(tag + "-open-child", CHILD)
    dump(tag + "-before-save-duplicate")
    if second:
        # second route: detail More menu first, fallback Create copy
        adb("shell", "input", "tap", "984", "212"); time.sleep(2)
        r = dump(tag + "-more-menu")
        print("JTX MORE MENU", texts(r), flush=True)
        if not try_tap([], ["Duplicate", "Create copy"],
                       tag + "-duplicate"):
            # More menu has no duplicate (Copy to clipboard only,
            # 51450332939); dismiss and use Create copy icon
            for i in range(3):
                adb("shell", "input", "tap", "200", "1400")
                time.sleep(1.5)
                r = dump(tag + f"-menu-dismiss{i}")
                if exact_nodes(r, "Create copy"):
                    break
                back(); time.sleep(1)
            if not try_tap([], ["Create copy"], tag + "-duplicate2"):
                adb("shell", "input", "tap", "74", "2238"); time.sleep(2)
        r = dump(tag + "-copy-menu")
        print("JTX COPY MENU", texts(r), flush=True)
        try_tap([], ["Copy as Todo", "Copy as Task", "Todo"],
                tag + "-copy-as-todo"); time.sleep(3)
    else:
        # detail bottom bar: Create copy icon (74,2238) 51412147555
        if not try_tap([], ["Create copy"], tag + "-duplicate"):
            adb("shell", "input", "tap", "74", "2238"); time.sleep(2)
        r = dump(tag + "-copy-menu")
        print("JTX COPY MENU", texts(r), flush=True)
        try_tap([], ["Copy as Todo", "Copy as Task", "Todo"], tag + "-copy-as-todo")
        time.sleep(3)
    time.sleep(3); r = dump(tag + "-after-save-duplicate")
    print("JTX AFTER DUP", texts(r), flush=True)
    # copy may open directly in editor/detail, or return to list
    editor = [n for n in exact_nodes(r, CHILD)
              if "EditText" in n.get("class", "")]
    if not editor:
        # fixed: duplicate stays on detail; go back to list, open
        # second subtask under parent (51436928517)
        for i in range(3):
            adb("shell", "input", "tap", "95", "212"); time.sleep(2)
            r = dump(tag + f"-back-list{i}")
            if exact_nodes(r, "Journals"):
                break
        open_task(tag + "-open-copy", CHILD, nth=1)
    # edit pencil FAB if on detail (not editor)
    r = dump(tag + "-copy-pre-edit")
    flat = " ".join((x[0] or "") for x in texts(r))
    if "Summary" not in flat:
        adb("shell", "input", "tap", "955", "2225"); time.sleep(2)
    dump(tag + "-copy-form")
    try:
        set_field(["description"], ["Description"], COPY_DESC, tag + "-copy-desc")
        hide_kb()
    except Exception as e:
        print("copy desc miss", e, flush=True)
        r = dump(tag + "-copy-desc0")
        print("JTX COPY FORM", texts(r), flush=True)
    pick_day(tag + "-copy", "20")
    dump(tag + "-before-save")
    adb("shell", "input", "tap", "955", "2225")
    time.sleep(4); dump(tag + "-after-save")
    sync(tag + "-post-copy")
    for i in range(8):
        state = get(); print("poll", i, state, flush=True)
        if state.get("copy_description"):
            break
        time.sleep(10)
        sync(tag + f"-poll-sync{i}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    # jtx first: DAVx5 tasks sync needs tasks provider present when
    # collection enabled (jtx-1815 evidence; 51325305228 Local only).
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "WRITE_CONTACTS", "POST_NOTIFICATIONS", "GET_ACCOUNTS",
                 "READ_EXTERNAL_STORAGE"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    comp = os.environ.get("COMPANION_APK", "")
    if comp and not os.path.exists(comp): comp = ""
    if not comp:
        raise RuntimeError("companion gate: COMPANION_APK=DAVx5")
    install_discover(comp, tag + "-davx5", "at.bitfire.davdroid")
    launch("at.bitfire.davdroid", tag + "-davx5")
    davx5_setup(tag + "-davx5", APP_URL + "/remote.php/dav",
                collections=(COLL,))
    launch(pkg, tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
