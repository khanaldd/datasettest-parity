#!/usr/bin/env python3
"""jtx-1366 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 20-21.
Bug: editing due date adds 00:00 time to all-day DTSTART.
Right: DTSTART;VALUE=DATE:<day15>, DUE date-only day20.
Seed empty VTODO collection; task built in-app. DAVx5 companion.
Picker days are current-month day numbers; dumps record month shown."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, dav, hrefs
from teamB_common import davx5_setup, dismiss_anr

PORT, PKG = 12504, "at.techbee.jtx"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
COLL, TITLE = "parity1366", "Parity allday 1366"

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
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//EN\r\n"
           "BEGIN:VTODO\r\nUID:parity1366seed\r\n"
           "DTSTAMP:20200101T000000Z\r\nSUMMARY:Parity seed 1366\r\n"
           "STATUS:NEEDS-ACTION\r\nEND:VTODO\r\nEND:VCALENDAR\r\n")
    print("seed put", c.req("PUT", cal_path() + "parity1366seed.ics",
          ics.encode(), {"Content-Type": "text/calendar"})[0], flush=True)
    return get()

def get():
    c = nc_client(PORT); tasks = []
    code, txt = dav(c, "PROPFIND", cal_path(), depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:getetag/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if h.endswith(".ics"):
            code2, ics = c.req("GET", h)
            t = {"raw_dtstart": None, "raw_due": None}
            for line in ics.splitlines():
                if line.startswith("DTSTART"):
                    t["raw_dtstart"] = line.strip()
                if line.startswith("DUE"):
                    t["raw_due"] = line.strip()
                if line.startswith("SUMMARY"):
                    t["SUMMARY"] = line.split(":", 1)[-1].strip()
            tasks.append(t)
    print("raw tasks", tasks, flush=True)
    mine = [x for x in tasks if x.get("SUMMARY") == TITLE]
    if not mine:
        return {"DTSTART_kind": None, "DUE_kind": None}
    x = mine[-1]
    def kind(raw):
        if not raw: return None
        return "datetime-00:00" if re.search(r"T00:00", raw) else \
            "date-only" if re.fullmatch(r"\d{8}", raw.strip()) else raw
    return {"DTSTART_kind": kind(x["raw_dtstart"]),
            "DUE_kind": kind(x["raw_due"])}

def pick_date(tag, labels, day):
    tap_any([], labels, tag + "-open"); time.sleep(2)
    r = dump(tag + "-picker")
    print("picker ui", texts(r), flush=True)
    # 51435893035: unset date shows Select date / Not set / OK with no
    # calendar grid; coord tap on Not set did not reveal days.
    # Tap Date icon / Not set row until day numbers appear.
    for i in range(4):
        t = " ".join((x[0] or "") for x in texts(r))
        if day in t.split():
            break
        # 51435893035 screenshot: Select-date dialog, checkbox left of
        # calendar icon (~180,1085) enables the date; grid then shows.
        adb("shell", "input", "tap", "180", "1085"); time.sleep(2)
        r = dump(tag + f"-calendar{i}")
        print("calendar ui", i, texts(r)[:20], flush=True)
    if not try_tap([], [day], tag + "-day"):
        raise RuntimeError(f"jtx1366 gate: day {day} not in picker ui={texts(r)}")
    dump(tag + "-before-save-date")
    tap_any([], ["OK", "Done", "Set"], tag + "-ok"); time.sleep(1.5)
    dump(tag + "-after-save-date")

def sync(tag):
    if try_tap([], ["Sync", "Refresh"], tag + "-sync"):
        time.sleep(6)
    dump(tag + "-synced")

def set_coord(label, val, name):
    for attempt in range(3):
        r = dump(name + f"-probe{attempt}")
        hit = exact_nodes(r, label)
        if not hit:
            raise RuntimeError(f"jtx1366 gate: label {label} absent")
        cx, cy = center(hit[0])
        adb("shell", "input", "tap", "540", str(cy)); time.sleep(1.2)
        clear_field(); type_value(val); hide_kb(); time.sleep(1)
        r = dump(name + f"-check{attempt}")
        if val in " ".join((x[0] or "") for x in texts(r)):
            return
    raise RuntimeError(f"jtx1366 gate: field {label} not set to {val!r}")

def do_task(tag, second=False):
    found = False
    for i in range(12):
        r = dump(f"{tag}-sync-probe{i}")
        t = " ".join((x[0] or "") for x in texts(r))
        print("JTX1366 POLL", i, texts(r)[:10], flush=True)
        if "Parity seed 1366" in t or COLL in t:
            found = True; break
        if "CalDAV" in t or "Parity DAV" in t:
            launch(PKG, tag + f"-relaunch{i}"); time.sleep(4); continue
        if exact_nodes(r, "Tasks"):
            try_tap([], ["Tasks"], tag + f"-tasks-tab{i}"); time.sleep(2)
            continue
        swipe("down", tag + f"-refresh{i}"); time.sleep(4)
    if not found:
        raise RuntimeError("jtx1366 gate: seed/collection not synced into jtx")
    dump(tag + "-tasks")
    # FAB (955,2225) 51315410503 screenshot; collection chosen in editor
    adb("shell", "input", "tap", "955", "2225"); time.sleep(3)
    r = dump(tag + "-form"); print("JTX FORM", texts(r), flush=True)
    # Collection dropdown is a popup: uiautomator dump returns an
    # empty hierarchy (51438950089) and closes it. Screencap-only
    # probe, then coordinate-tap candidate items, verifying the
    # form shows COLL after each try.
    import subprocess as _sp
    def shot(name):
        with open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"),
                               name + ".png"), "wb") as f:
            f.write(_sp.run(["adb", "exec-out", "screencap", "-p"],
                            capture_output=True).stdout)
    r0 = dump(tag + "-coll-form-check")
    if COLL in " ".join((x[0] or "") for x in texts(r0)):
        selected = True; cand_ys = ()
    elif "Collection" not in " ".join((x[1] or "") for x in texts(r0)):
        raise RuntimeError("jtx1366 gate: no collection row in form "
                           "(51446787942; collection not in jtx)")
    else:
        selected = False
        cand_ys = (505, 530, 560, 620)
    for cand_y in cand_ys:
        adb("shell", "input", "tap", "855", "412"); time.sleep(2)
        shot(tag + f"-coll-dropdown-{cand_y}")
        adb("shell", "input", "tap", "170", str(cand_y)); time.sleep(2)
        r = dump(tag + f"-coll-after-{cand_y}")
        t = " ".join((x[0] or "") for x in texts(r))
        print("JTX COLL TRY", cand_y, texts(r)[:6], flush=True)
        if COLL in t:
            selected = True; break
        if "Summary" not in t:  # tap landed elsewhere; back to form
            back(); time.sleep(2); dump(tag + f"-coll-back-{cand_y}")
    if not selected:
        raise RuntimeError(f"jtx1366 gate: collection {COLL} not selected")
    set_coord("Summary", TITLE, tag + "-title")
    hide_kb(); dump(tag + "-title-typed")
    try:
        set_coord("Description", "All-day task 1366", tag + "-desc")
    except Exception as e:
        print("desc miss", e, flush=True)
    pick_date(tag + "-start", ["Start(ed)", "Start"], "15")
    pick_date(tag + "-due", ["Due", "Due date"], "16")
    swipe("up", tag + "-prio-scroll"); time.sleep(1)
    if try_tap([], ["Priority", "No priority"], tag + "-prio-open"):
        time.sleep(1.5); dump(tag + "-prio-list")
        try_tap([], ["High", "1"], tag + "-prio-pick"); time.sleep(1)
    try:
        set_field(["categor"], ["Categories", "Category"], "parity",
                  tag + "-cat")
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1)
    except Exception as e:
        print("category miss", e, flush=True)
    dump(tag + "-before-save-create")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save-create")
    time.sleep(4); dump(tag + "-after-save-create")
    sync(tag + "-post-create")
    for i in range(8):
        st = get(); print(tag, "created poll", i, st, flush=True)
        if st.get("DTSTART_kind"):
            break
        swipe("down", tag + f"-create-refresh{i}"); time.sleep(8)
    if not st.get("DTSTART_kind"):
        raise RuntimeError("jtx1366 gate: created task not on server "
                           "(wrong collection / sync)")
    tap_any([], [TITLE], tag + "-open"); time.sleep(2); dump(tag + "-open-state")
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2)
    dump(tag + "-edit-form")
    pick_date(tag + "-due2", ["Due", "Due date"], "21" if second else "20")
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")  # BUG STEP
    time.sleep(4); dump(tag + "-after-save")
    sync(tag + "-post-edit")
    for i in range(6):
        state = get(); print("poll", i, state, flush=True)
        if state.get("DTSTART_kind"):
            break
        time.sleep(10)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    comp = os.environ.get("COMPANION_APK", "")
    if comp and not os.path.exists(comp): comp = ""
    # jtx first + teamB davx5_setup (1815 route; davx5_common route
    # left parity1366 out of jtx, 51440958338 form had no collection)
    pkg = install_discover(apk, tag, PKG)
    if comp:
        install_discover(comp, tag + "-davx5", "at.bitfire.davdroid")
        launch("at.bitfire.davdroid", tag + "-davx5")
        davx5_setup(tag + "-davx5", APP_URL + "/remote.php/dav",
                    collections=(COLL,))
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
