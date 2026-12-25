#!/usr/bin/env python3
"""tasks-1407 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'copied_subtasks_RELATED_TO': 'absent'} Right: {'copied_subtasks_RELATED_TO': 'copied parent UID'}
Seed/check: API discovery on ['/remote.php/dav/calendars/parity/', '/index.php/apps/tasks/'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: FLAG mirror URL verify; direct CalDAV account (no companion), seed parent+2 subtasks RELATED-TO via CalDAV PUT, Tasks web pin/NC31 compat, copy+move menu labels."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
_dismiss_orig = dismiss_dialogs
def dismiss_dialogs(r, tag):
    try:
        return _dismiss_orig(r, tag)
    except Exception as e:
        print("dismiss tolerant", e, flush=True); return dump(tag + "-dismiss-retry")
from api import Client, wait_health
from nc_common import nc_client, enable_app, mkcalendar, all_ics, delete_matching, ics_field, put_ics
PORT = 12707
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'org.tasks'
ENDPOINTS = ['/remote.php/dav/calendars/parity/', '/index.php/apps/tasks/']
STEPS = [('tap', ['List 1', 'Parity List 1']), ('tap', ['Parity parent']), ('tap', ['More options', 'Menu', 'Copy']), ('tap', ['Copy', 'Duplicate']), ('tap', ['Move', 'Move to list']), ('tap', ['List 2', 'Parity List 2']), ('tap', ['Sync', 'Refresh']), ('save', [])]
_token = None
def _ics(uid, summary, parent=None):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Parity//1407//EN",
             "BEGIN:VTODO", f"UID:{uid}", "DTSTAMP:20260101T000000Z",
             f"SUMMARY:{summary}"]
    if parent: lines.append(f"RELATED-TO;RELTYPE=PARENT:{parent}")
    lines += ["END:VTODO", "END:VCALENDAR", ""]
    return "\r\n".join(lines)
def seed():
    c = nc_client(PORT); enable_app(c, "tasks")
    mkcalendar(c, USER, "parity1407list1", "List 1", components="VTODO")
    mkcalendar(c, USER, "parity1407list2", "List 2", components="VTODO")
    delete_matching(c, USER, ["parity1407list1", "parity1407list2"], "Parity parent")
    delete_matching(c, USER, ["parity1407list1", "parity1407list2"], "Parity sub")
    put_ics(c, USER, "parity1407list1", "parity1407-parent", _ics("parity1407-parent@example.com", "Parity parent"))
    put_ics(c, USER, "parity1407list1", "parity1407-sub1", _ics("parity1407-sub1@example.com", "Parity sub 1", "parity1407-parent@example.com"))
    put_ics(c, USER, "parity1407list1", "parity1407-sub2", _ics("parity1407-sub2@example.com", "Parity sub 2", "parity1407-parent@example.com"))
    return get()
def get():
    c = nc_client(PORT)
    rows = []
    for cal, href, txt in all_ics(c, USER, ["parity1407list2"]):
        rows.append({"summary": ics_field(txt, "SUMMARY"), "uid": ics_field(txt, "UID"),
                     "related_to": ics_field(txt, "RELATED-TO")})
    print("list2 rows", rows, flush=True)
    parent = next((r for r in rows if r["summary"] == "Parity parent"), None)
    subs = [r for r in rows if (r["summary"] or "").startswith("Parity sub")]
    if not parent or len(subs) < 2:
        # 51734118657: copy present with RELATED-TO absent = wrong.
        # Missing copy is harness failure, NOT the wrong value.
        return {"copied_subtasks_RELATED_TO": "missing"}
    if all(r["related_to"] == parent["uid"] for r in subs):
        return {"copied_subtasks_RELATED_TO": "copied parent UID"}
    return {"copied_subtasks_RELATED_TO": "absent"}
def tasks_setup(tag):
    """51300750439: Tasks opens on My Tasks (local), no account form.
    Walk More options -> Settings -> Accounts/Add CalDAV, dumping each
    screen, until a server/user/pass form appears; then fill it."""
    for step in range(12):
        r = dump(tag + f"-walk{step}"); r = dismiss_dialogs(r, tag)
        print("TASKS WALK", step, texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if len(edits) >= 2 and any(k in t.lower() for k in ("server", "url", "username", "password", "caldav")):
            break
        acted = False
        for lab in ["Nextcloud", "Not signed in", "Add account", "CalDAV", "Accounts", "Account", "Synchronization", "Settings",
                    "Add CalDAV account", "Sign in", "Log in"]:
            if exact_nodes(r, lab):
                print("tasks walk tap", lab, flush=True)
                try_tap([], [lab], tag + f"-walk{step}-tap"); time.sleep(2.5); acted = True; break
        if acted: continue
        if exact_nodes(r, "More options"):
            try_tap([], ["More options"], tag + f"-walk{step}-more"); time.sleep(2); continue
        # drawer: swipe from left edge
        adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1)  # close menu
        # 51347041229: hamburger is bottom-left (75,2260), not top-left;
        # top-left tap exited to launcher.
        adb("shell", "input", "tap", "75", "2260"); time.sleep(2)
        r = dump(tag + "-drawer-probe")
        if not exact_nodes(r, "Settings"):
            adb("shell", "input", "swipe", "30", "1200", "800", "1200", "500"); time.sleep(2)
        r = dump(tag + f"-walk{step}-drawer"); print("TASKS DRAWER", texts(r), flush=True)
        if not any(exact_nodes(r, lab) for lab in ("Settings", "Accounts", "Add account")):
            raise RuntimeError(f"tasks setup gate: no route to account form ui={texts(r)}")
    else:
        raise RuntimeError("tasks setup gate: account form never appeared")
    # 51355463313 form: User/Password/URL + Server type Unknown dropdown.
    hide_kb(); time.sleep(1)
    for rid, val in [("user", USER), ("password", PASS),
                     ("url", APP_URL + "/remote.php/dav/")]:
        try: set_field_by_rid(rid, val, tag + "-" + rid)
        except Exception as e: print("tasks rid fill miss", rid, e, flush=True)
    hide_kb(); time.sleep(1); r = dump(tag + "-form-filled")
    print("TASKS FORM FILLED", texts(r), flush=True)
    if exact_nodes(r, "Unknown"):
        try_tap([], ["Unknown"], tag + "-server-type"); time.sleep(2)
        r = dump(tag + "-server-types"); print("SERVER TYPES", texts(r), flush=True)
        try_tap([], ["Nextcloud"], tag + "-type-nextcloud"); time.sleep(2)
    hide_kb(); dump(tag + "-setup-filled")
    swipe("up", tag + "-form-scroll"); time.sleep(1); dump(tag + "-form-scrolled")
    # 51347024521: submit is save icon top-left (72,200); tap_any "Add"
    # matched the "Add account" title. Tap icon if that title is present.
    r = dump(tag + "-submit-probe2")
    if exact_nodes(r, "Add account"):
        adb("shell", "input", "tap", "72", "200"); print("tasks submit via save icon", flush=True)
    else:
        tap_any(["login", "connect", "save", "done", "next"],
                ["Log in", "Login", "Sign in", "Connect", "Save", "Done", "Next"],
                tag + "-submit")
    time.sleep(8); r = dump(tag + "-after-setup"); print("TASKS AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    for lab in ["OK", "Allow", "Continue", "Skip", "Done"]:
        if exact_nodes(r, lab):
            try_tap([], [lab], tag + "-post"); time.sleep(3); r = dump(tag + "-post2"); break
    print("TASKS READY UI", texts(r), flush=True)

def do_task(tag, second=False):
    # after account save we are in Settings; back to main, open drawer.
    for i in range(3):
        r = dump(tag + f"-nav{i}"); print("TASKS NAV", texts(r), flush=True)
        if exact_nodes(r, "List 1") or exact_nodes(r, "Parity parent"):
            break
        if exact_nodes(r, "Settings"):
            adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2); continue
        adb("shell", "input", "tap", "75", "2260"); time.sleep(2)
    time.sleep(3); dump(tag + "-nav-end")  # allow sync
    # 51754059300 (13.0.1): My Tasks empty, drawer lists off-screen,
    # parent not synced yet. Poll with pull-refresh until parent shows.
    for i in range(15):
        r = dump(tag + f"-syncwait{i}")
        print("TASKS SYNCWAIT", i, texts(r)[:8], flush=True)
        if exact_nodes(r, "Parity parent"):
            break
        if exact_nodes(r, "List 1") and not exact_nodes(r, "My Tasks"):
            try_tap([], ["List 1"], tag + "-open-list1"); time.sleep(3); continue
        # BACK exited to launcher in 51756158444; relaunch if needed.
        if not exact_nodes(r, "My Tasks"):
            launch(PKG, tag + f"-syncwait{i}"); time.sleep(3); continue
        if i % 5 == 4:
            adb("shell", "input", "tap", "75", "2260"); time.sleep(2)
            r = dump(tag + f"-syncwait{i}-drawer")
            print("TASKS DRAWER2", texts(r), flush=True)
            if exact_nodes(r, "List 1"):
                try_tap([], ["List 1"], tag + "-drawer-list1")
                time.sleep(3); continue
            adb("shell", "input", "swipe", "400", "1800", "400", "800", "400")
            time.sleep(1); r = dump(tag + f"-syncwait{i}-drawer2")
            print("TASKS DRAWER3", texts(r), flush=True)
            if exact_nodes(r, "List 1"):
                try_tap([], ["List 1"], tag + "-drawer-list1b")
                time.sleep(3); continue
            adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1)
            continue
        adb("shell", "input", "swipe", "540", "600", "540", "1600", "500")
        time.sleep(5)
    # Open List 1, long-press parent -> Copy; long-press copy -> Move.
    r = dump(tag + "-list-probe")
    if not exact_nodes(r, "Parity parent"):
        try_tap([], ["List 1"], tag + "-open-list1"); time.sleep(3)
    dump(tag + "-before-save")
    long_press_text("Parity parent", tag + "-longpress-parent"); time.sleep(2)
    r = dump(tag + "-copy-menu"); print("COPY MENU", texts(r), flush=True)
    if not try_tap([], ["Copy", "Duplicate"], tag + "-copy"):
        adb("shell", "input", "tap", "1020", "200")  # selection overflow; time.sleep(2)
        r = dump(tag + "-copy-menu2"); print("COPY MENU2", texts(r), flush=True)
        tap_any([], ["Copy", "Duplicate"], tag + "-copy2")
    time.sleep(2); r = dump(tag + "-copy-dialog"); print("COPY DIALOG", texts(r), flush=True)
    if exact_nodes(r, "Copy selected tasks?"):
        try_tap([], ["OK"], tag + "-copy-ok"); time.sleep(3)
    r = dump(tag + "-after-copy"); print("AFTER COPY", texts(r), flush=True)
    parents = exact_nodes(r, "Parity parent")
    print("tasks1407 parents", len(parents), flush=True)
    # 51741409497 fixed also absent when move immediately after copy;
    # sync copy first so RemoteParent is set/uploaded, then move.
    adb("shell", "input", "swipe", "540", "600", "540", "1600", "500")
    for i in range(15):
        time.sleep(4)
        c = nc_client(PORT)
        rows = [(ics_field(t, "SUMMARY"), ics_field(t, "RELATED-TO"))
                for cal, href, t in all_ics(c, USER, ["parity1407list1"])]
        print("tasks1407 copy-sync poll", i, rows, flush=True)
        if len([r for r in rows if (r[0] or "").startswith("Parity sub")]) >= 4:
            break
    r = dump(tag + "-after-copy-sync")
    parents = exact_nodes(r, "Parity parent")
    print("tasks1407 parents after sync", len(parents), flush=True)
    x, y = center(parents[-1])  # the copy, not the original
    adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900"); time.sleep(2)
    r = dump(tag + "-move-menu"); print("MOVE MENU", texts(r), flush=True)
    if not try_tap([], ["Move", "Move to list", "Move to"], tag + "-move"):
        try_tap([], ["More options"], tag + "-move-more"); time.sleep(2)
        r = dump(tag + "-move-menu2"); print("MOVE MENU2", texts(r), flush=True)
        tap_any([], ["Move", "Move to list", "Move to"], tag + "-move2")
    time.sleep(2); r = dump(tag + "-move-targets"); print("MOVE TARGETS", texts(r), flush=True)
    tap_any([], ["List 2"], tag + "-move-list2"); time.sleep(3)
    dump(tag + "-after-save")
    # Force sync: pull-refresh + drawer sync affordances (list2 was
    # empty on server in 51381990971; copy PUT to list1 only).
    adb("shell", "input", "swipe", "540", "600", "540", "1600", "500"); time.sleep(5)
    try_tap([], ["Sync", "Refresh", "Synchronize"], tag + "-sync")
    adb("shell", "input", "tap", "75", "2260"); time.sleep(2)
    r = dump(tag + "-drawer-sync"); print("DRAWER SYNC", texts(r), flush=True)
    try_tap([], ["Sync", "Refresh", "Synchronize now", "Sync now"], tag + "-drawer-sync-tap")
    time.sleep(3); adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
    for i in range(20):
        time.sleep(4)
        g = get(); print("tasks1407 poll", g, flush=True)
        if g.get("copied_subtasks_RELATED_TO") not in (None, "absent"):
            break
    dump(tag + "-synced")
def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    tasks_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
