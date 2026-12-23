#!/usr/bin/env python3
"""jtx-1815 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 14-15.
Bug: move to another collection recreates task, CREATED reset.
Right: CREATED 2020-01-01T00:00:00Z preserved + edited fields.
Seed CalDAV VTODO collections parity-src/parity-dst. Companion DAVx5."""
import os, sys, time, re, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, dav, hrefs
from teamB_common import davx5_setup, dismiss_anr

PORT, PKG = 12406, "at.techbee.jtx"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
SRC, DST, UID = "parity-src", "parity-dst", "parity1815"
ICS = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//EN\r\n"
       "BEGIN:VTODO\r\nUID:parity1815\r\nDTSTAMP:20200101T000000Z\r\n"
       "CREATED:20200101T000000Z\r\nSUMMARY:Parity seed task 1815\r\n"
       "DESCRIPTION:Seed description\r\nDUE:20270110T120000Z\r\n"
       "PRIORITY:5\r\nSTATUS:NEEDS-ACTION\r\nEND:VTODO\r\nEND:VCALENDAR\r\n")

def cal_path(name):
    return f"/remote.php/dav/calendars/{USER}/{name}/"

def seed():
    c = nc_client(PORT)  # ensure_installed inside: round4 DAV 302s
    # were the web installer (installed=false), not a DAV failure.
    if not enable_app(c, "tasks"):
        print("tasks app not enabled; CalDAV VTODO seed continues "
              "(DAV is core), web Tasks route may be unavailable", flush=True)
    for name in (SRC, DST):
        body = (b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
                b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
                b"<d:displayname>" + name.encode() + b"</d:displayname>"
                b"<c:supported-calendar-component-set>"
                b'<c:comp name="VTODO"/></c:supported-calendar-component-set>'
                b"</d:prop></d:set></c:mkcalendar>")
        print("mkcalendar", name, dav(c, "MKCALENDAR", cal_path(name), body)[0],
              flush=True)
        code, txt = dav(c, "PROPFIND", cal_path(name), depth=1,
                        body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                             b"<d:prop><d:getetag/></d:prop></d:propfind>")
        for h in hrefs(txt):
            if h.endswith(".ics"):
                print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    code, txt = c.req("PUT", cal_path(SRC) + UID + ".ics", ICS.encode(),
                      {"Content-Type": "text/calendar"})
    print("seed put", code, str(txt)[:300], flush=True)
    if code in (301, 302, 303, 307, 308):
        raise RuntimeError(f"seed gate: VTODO PUT {code} redirect "
                           "(Nextcloud not installed / trusted domain?) "
                           f"body={str(txt)[:300]}")
    if code not in (200, 201, 204):
        raise RuntimeError(f"seed gate: VTODO PUT {code} body={str(txt)[:300]}")
    # Verify stored, not just accepted.
    code, txt = c.req("GET", cal_path(SRC) + UID + ".ics")
    print("seed get-back", code, "CREATED" in txt, flush=True)
    if code != 200 or UID not in txt:
        raise RuntimeError(f"seed gate: VTODO not stored, GET {code}")
    return get()

def _parse(txt):
    out = {}
    for field in ("CREATED", "SUMMARY", "DESCRIPTION", "DUE", "PRIORITY",
                  "CATEGORIES", "UID"):
        m = re.search(rf"^{field}[^:]*:(.+)$", txt, re.M)
        out[field] = m.group(1).strip() if m else None
    return out

def get():
    c = nc_client(PORT)
    result = {}
    for name in (SRC, DST):
        code, txt = dav(c, "PROPFIND", cal_path(name), depth=1,
                        body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                             b"<d:prop><d:getetag/></d:prop></d:propfind>")
        found = None
        for h in hrefs(txt):
            if h.endswith(".ics"):
                code2, ics = c.req("GET", h)
                if UID in ics or "Parity" in ics:
                    found = _parse(ics)
        result[name] = found
    print("jtx raw state", result, flush=True)
    dst = result.get(DST)
    if not dst:
        return {"CREATED": None}
    created = dst.get("CREATED") or ""
    if created.startswith("20200101"):
        return {"CREATED": "2020-01-01T00:00:00Z"}
    return {"CREATED": "reset to move/sync time"}

def sync_davx5(tag):
    if try_tap([], ["Sync", "Refresh"], tag + "-sync"):
        time.sleep(6)
    dump(tag + "-synced")

def do_task(tag, second=False):
    # Round5 jtx-1815 51284011850: app opened on Journals with the
    # navigation drawer showing only the Local collection (DAVx5
    # COMPANION_APK unset, nothing synced), and the arm died on
    # 'no tap target explore-buggy-src'. Navigate properly: Tasks
    # tab first, close the drawer, poll for the synced collection
    # OR the seed task itself; if neither appears, raise the named
    # companion/sync gate with the UI instead of a tap miss.
    r = dump(tag + "-home")
    print("JTX HOME", texts(r), flush=True)
    # 51345788781: blind back() for drawer-close exited jtx into
    # DAVx5, then SRC matched in DAVx5 and opened collection
    # settings. Never back(); relaunch jtx if DAVx5 is foreground,
    # poll Tasks list for the seed task itself.
    found = None
    for i in range(10):
        r = dump(f"{tag}-src-probe{i}")
        t = " ".join((x[0] or "") for x in texts(r))
        print("JTX POLL", i, texts(r)[:10], flush=True)
        if "Parity seed task 1815" in t:
            found = "Parity seed task 1815"; break
        if "CalDAV" in t or "Parity DAV" in t or "Synchronization" in t:
            print("jtx: DAVx5 foreground, relaunch jtx", flush=True)
            launch(PKG, tag + f"-relaunch{i}"); time.sleep(4); continue
        if exact_nodes(r, "Tasks"):
            try_tap([], ["Tasks"], tag + f"-tasks-tab{i}"); time.sleep(2)
            continue
        swipe("down", tag + f"-refresh{i}"); time.sleep(4)
    if not found:
        raise RuntimeError(
            f"jtx gate: seed task not synced into jtx Tasks "
            f"(DAVx5 companion/sync) ui={texts(r)}")
    tap_any([], ["Parity seed task 1815"], tag + "-task"); time.sleep(2)
    dump(tag + "-task-open")
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2); dump(tag + "-form")
    set_field(["title", "summary"], ["Title", "Summary"],
              "Parity moved task 1815", tag + "-title")
    set_field(["description"], ["Description"], "Updated description 1815",
              tag + "-desc")
    if try_tap([], ["Due", "Due date"], tag + "-due-open"):
        time.sleep(2); dump(tag + "-due-picker")
        try_tap([], ["15"], tag + "-due-15")
        dump(tag + "-before-save-due")
        try_tap([], ["OK", "Done", "Set"], tag + "-due-ok"); time.sleep(1.5)
        dump(tag + "-after-save-due")
    if try_tap([], ["Priority"], tag + "-prio-open"):
        time.sleep(1.5); dump(tag + "-prio-list")
        try_tap([], ["High", "1"], tag + "-prio-high"); time.sleep(1.5)
    try:
        set_field(["categor"], ["Categories", "Category"], "parity", tag + "-cat")
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1)
    except Exception as e:
        print("category miss", e, flush=True)
    dump(tag + "-before-save-edits")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save-edits")
    time.sleep(4); dump(tag + "-after-save-edits")
    sync_davx5(tag + "-post-edit")
    # move: menu on task detail/list
    try_tap([], ["Parity moved task 1815"], tag + "-reopen"); time.sleep(2)
    dump(tag + "-before-move")
    # 51435880698: "Collection" matched the row icon, no picker.
    # Route A (main): More menu -> move item. Route B (second):
    # tap collection row centre. Fall back to the other if needed.
    def via_more():
        if not try_tap([], ["More"], tag + "-menu"):
            return False
        time.sleep(1.5); r = dump(tag + "-menu-open")
        print("JTX MENU", texts(r), flush=True)
        return try_tap([], ["Move", "Change collection", "Move to",
                            "Collection"], tag + "-move-open")
    def via_row():
        adb("shell", "input", "tap", "540", "390"); time.sleep(2)
        r = dump(tag + "-row-open")
        print("JTX ROW OPEN", texts(r)[:16], flush=True)
        return DST in " ".join((x[0] or "") for x in texts(r))
    routes = [via_row, via_more] if second else [via_more, via_row]
    opened = False
    for fn in routes:
        if fn():
            time.sleep(2); r = dump(tag + "-collections")
            if DST in " ".join((x[0] or "") for x in texts(r)):
                opened = True; break
            print("move route opened but no DST in ui", texts(r)[:16], flush=True)
    if not opened:
        r = dump(tag + "-move-gate")
        raise RuntimeError(f"jtx1815 gate: no move picker with {DST} ui={texts(r)}")
    dump(tag + "-before-save")
    tap_any([], [DST, "parity-dst"], tag + "-pick-dst")  # BUG STEP
    time.sleep(2); dump(tag + "-move-confirm-probe")
    try_tap([], ["OK", "Move", "Confirm", "Yes"], tag + "-move-confirm")
    time.sleep(4); dump(tag + "-after-save")
    sync_davx5(tag + "-post-move")
    for i in range(6):
        state = get(); print("move poll", i, state, flush=True)
        if state.get(DST):
            break
        time.sleep(10)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    comp = os.environ.get("COMPANION_APK", "")
    if comp and not os.path.exists(comp): comp = ""
    # jtx first: DAVx5 tasks sync needs the tasks provider present
    # when collections are enabled (51382964099: enabled+sync, no
    # REPORT, task never reached jtx).
    pkg = install_discover(apk, tag, PKG)
    if comp:
        install_discover(comp, tag + "-davx5", "at.bitfire.davdroid")
        launch("at.bitfire.davdroid", tag + "-davx5")
        davx5_setup(tag + "-davx5", APP_URL + "/remote.php/dav",
                    collections=(SRC, DST))
    else:
        print("COMPANION GATE: COMPANION_APK (DAVx5) not set", flush=True)
    for perm in ("READ_CALENDAR", "WRITE_CALENDAR", "READ_CONTACTS",
                 "WRITE_CONTACTS", "POST_NOTIFICATIONS", "GET_ACCOUNTS",
                 "READ_EXTERNAL_STORAGE"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    launch(pkg, tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
