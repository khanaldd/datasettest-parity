#!/usr/bin/env python3
"""opentasks-829 prove. Tier B.
Wrong: task in List 1+List 2 after move. Right: List 2 only.
Fix 51286820024: old stub seed was unauthenticated discovery (401/404)
and setup_server_login hunted fields on OpenTasks' local-only home.
OpenTasks has no server login: seed NC CalDAV (List 1/List 2 VTODO +
Parity task in List 1), DAVx5 companion syncs, move in OpenTasks,
force sync, read back both calendars. NOT PROVEN."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
_common.dismiss_dialogs = _dismiss_anr
import nc_common as _nc
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, ics_field, put_ics,
                       companion_login, dav, cal_path)

PORT, PKG = 12708, "org.dmfs.tasks"
APP_URL = f"http://10.0.2.2:{PORT}"
BASE = f"http://127.0.0.1:{PORT}"
TITLE, UID = "Parity task", "parity829"
LISTS = [("parity-list1", "List 1"), ("parity-list2", "List 2")]
ICS = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//EN\r\n"
       "BEGIN:VTODO\r\nUID:parity829\r\nDTSTAMP:20260101T000000Z\r\n"
       "SUMMARY:Parity task\r\nSTATUS:NEEDS-ACTION\r\nCOLOR:#3F51B5\r\n"
       # Fix 620f24e: deleted-copy creation fails only when instance
       # columns present (dated task); undated seed moved clean
       # 51753274203/51755226933. Seed start+due.
       "DTSTART:20260102T100000Z\r\nDUE:20260102T110000Z\r\n"
       "RRULE:FREQ=DAILY;COUNT=5\r\n"
       "END:VTODO\r\nEND:VCALENDAR\r\n")

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER)
    if not enable_app(c, "tasks"):
        print("tasks web app not enabled; CalDAV seed continues "
              "(website arm gate)", flush=True)
    cu = nc_client(PORT)
    for name, disp in LISTS:
        mkcalendar(cu, USER, name, disp, components="VTODO")
        # List color null -> ViewTaskFragment ColorFieldAdapter NPE on
        # task open (51747687683, 51750917782; task COLOR seed did not
        # fix). Same PROPPATCH as opentasks-923.
        _body = (b'<?xml version="1.0"?><d:propertyupdate xmlns:d="DAV:" '
                 b'xmlns:a="http://apple.com/ns/ical/"><d:set><d:prop>'
                 b'<a:calendar-color>#FF0000FF</a:calendar-color>'
                 b'</d:prop></d:set></d:propertyupdate>')
        print("proppatch color", name,
              dav(cu, "PROPPATCH", cal_path(USER, name), _body), flush=True)
    delete_matching(cu, USER, [n for n, _ in LISTS], TITLE)
    put_ics(cu, USER, "parity-list1", UID, ICS)
    return get()

def get():
    cu = nc_client(PORT)
    found = []
    for cal, href, txt in all_ics(cu, USER, [n for n, _ in LISTS]):
        if TITLE in txt:
            found.append({"calendar": cal, "href": href,
                          "summary": ics_field(txt, "SUMMARY")})
    print("task_in", found, flush=True)
    disp = dict(LISTS)
    return {"task_in": [disp.get(f["calendar"], f["calendar"]) for f in found]}

def sync_davx5(tag):
    # 51734083987: substr "Synchronize" matched a collection switch
    # ("synchronize this collection") and toggled List 1 OFF.
    launch("at.bitfire.davdroid", tag + "-davx5"); time.sleep(3)
    r = dump(tag + "-davx5-home"); print("DAVX5 HOME", texts(r), flush=True)
    if not exact_nodes(r, "Synchronize now"):
        if exact_nodes(r, USER):
            try_tap([], [USER], tag + "-davx5-account"); time.sleep(3)
            r = dump(tag + "-davx5-acct")
            print("DAVX5 ACCT", texts(r), flush=True)
    if not try_tap([], ["Synchronize now"], tag + "-davx5-sync"):
        adb("shell", "input", "tap", "800", "2230")  # green FAB
        print("davx5 sync via FAB coord", flush=True)
    time.sleep(10); dump(tag + "-davx5-synced")

def do_task(tag, second=False):
    sync_davx5(tag + "-pre")
    for _i in range(6):
        launch(PKG, tag); time.sleep(3)
        r = dump(tag + "-ready")
        if exact_nodes(r, "Tasks") and not exact_nodes(r, "CardDAV"):
            break
        print("opentasks not foreground, retry", _i, texts(r)[:6], flush=True)
        time.sleep(5)
    opened = False
    for attempt in range(3):
        tap_any([], ["List 1"], tag + "-list1"); time.sleep(2)
        dump(tag + "-list1-open")
        if attempt == 2:
            # 51741566973: tap task crashes OpenTasks; try long-press menu
            long_press_text(TITLE, tag + "-task-longpress"); time.sleep(2)
            r = dump(tag + "-task-menu")
            print("TASK MENU", texts(r)[:20], flush=True)
            if try_tap([], ["Move", "Move to list", "Edit"], tag + "-menu-item"):
                time.sleep(2); r = dump(tag + "-task-open")
                print("TASK OPEN menu", texts(r)[:12], flush=True)
                opened = not exact_nodes(r, "CardDAV") and \
                    not exact_nodes(r, "OpenTasks keeps stopping")
                if opened: break
            continue
        tap_any([], [TITLE], tag + "-task"); time.sleep(2)
        r = dump(tag + "-task-open")
        print("TASK OPEN", texts(r)[:12], flush=True)
        if exact_nodes(r, "OpenTasks keeps stopping"):
            print("opentasks crash on task open", attempt, flush=True)
            lc = adb("shell", "logcat", "-d").stdout
            print("\n".join([l for l in lc.splitlines()
                             if "AndroidRuntime" in l or "dmfs" in l])[-4000:],
                  flush=True)
            try_tap([], ["Close app"], tag + "-crash-close"); time.sleep(2)
            launch(PKG, tag); time.sleep(3); dump(tag + "-ready2")
            continue
        if exact_nodes(r, "CardDAV"):
            print("davx5 foreground, relaunch opentasks", attempt, flush=True)
            launch(PKG, tag); time.sleep(3); dump(tag + "-ready2")
            continue
        opened = True; break
    if not opened:
        raise RuntimeError("opentasks editor gate: task open crashes/DAVx5")
    # If long-press Move opened list picker directly, List 2 may be visible
    r = dump(tag + "-editor")
    if not exact_nodes(r, "List 2"):
        try_tap(["edit"], ["Edit"], tag + "-edit"); time.sleep(2)
        dump(tag + "-editor2")
        if try_tap([], ["List 1", "List", "Calendar"], tag + "-list-open"):
            time.sleep(1.5); dump(tag + "-list-picker")
    tap_any([], ["List 2"], tag + "-list2"); time.sleep(1.5)
    dump(tag + "-before-save")
    try_tap(["save", "done"], ["Save", "Done", "OK"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    sync_davx5(tag + "-post")
    # 51753274203 buggy right immediately after post sync; report says
    # old copy restored ~1min later (deleted vs marked-deleted). Wait +
    # resync cycles, poll for duplicate end-state.
    for i in range(3):
        time.sleep(45)
        sync_davx5(tag + f"-post{i+2}")
        g = get(); print("829 restore poll", i, g, flush=True)
        if len(g["task_in"]) >= 2:
            break

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    if before["task_in"] != ["List 1"]:
        raise RuntimeError(f"seed gate: task not only in List 1: {before}")
    pkg = install_discover(apk, tag, PKG)
    if not companion_login(tag, PORT, pkg="at.bitfire.davdroid"):
        raise RuntimeError("companion gate: COMPANION_APK=DAVx5 "
                           "4.4.3.2-ose required (workflow downloads it)")
    for disp in ("List 1", "List 2"):  # enable collections in DAVx5
        _r=dump(tag+"-davx5-perm0"); print("PERM0",texts(_r),flush=True)
        if try_tap([],["Manage permissions"],tag+"-manage-perm"):
            time.sleep(2)
            for _i in range(6):
                _r=dump(tag+f"-perm{_i}"); print("PERM",texts(_r),flush=True)
                if try_tap([],["Allow","Allow all","ALLOW","Grant"],tag+f"-allow{_i}"):
                    time.sleep(1.5); continue
                # system settings toggles: tap switches right side
                _sw=[n for n in nodes(_r) if n.get("checkable")=="true" and n.get("checked")!="true"]
                if _sw: tap_node(_sw[0]); time.sleep(1.5); continue
                break
            back(); time.sleep(2)
        _r=dump(tag+"-davx5-coll"); print("COLLECTIONS",texts(_r),flush=True)
        _hit=[n for n in nodes(_r) if (n.get("text") or "")==disp]
        if _hit:
            _x,_y=center(_hit[0]); adb("shell","input","tap","970",str(_y)); print("enable switch",disp,_y,flush=True)
        else: print("collection not found",disp,flush=True)
        time.sleep(1)
    launch(pkg, tag); time.sleep(3); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

# DAVx5 4.4.3 first screen is Generic login list (51301517703):
# setup_server_login hunted fields there. Tap URL+username first.
_orig_nc_setup = _nc.setup_server_login
def _davx5_setup(tag, app_url, user=None, password=None, extra_fields=()):
    for step in range(12):
        r = dump(tag + f"-davx5-probe{step}"); print("DAVX5 UI", texts(r), flush=True)
        if any("Login with URL and user name" in (n.get("text") or "") for n in nodes(r)):
            hit=[n for n in nodes(r) if (n.get("text") or "")=="Login with URL and user name"]
            x,y=center(hit[0]); adb("shell","input","tap","540",str(y))
            time.sleep(3); r=dump(tag + "-davx5-form"); print("DAVX5 FORM", texts(r), flush=True)
            if any("Login with URL and user name" in (n.get("text") or "") for n in nodes(r)):
                # 51313908421: row tap only selects radio; Continue advances
                cont=[n for n in nodes(r) if (n.get("text") or "")=="Continue"]
                if cont: tap_node(cont[0])
                else: tap_node(hit[0])
                time.sleep(3); r=dump(tag + "-davx5-form2"); print("DAVX5 FORM2", texts(r), flush=True)
            break
        acted=False
        for lab in ["Next","Add account","Get started","Continue","Skip","Done","Allow"]:
            hit=[n for n in nodes(r) if (n.get("text") or "")==lab or (n.get("content-desc") or "")==lab]
            if hit: tap_node(hit[0]); time.sleep(2); acted=True; break
        if not acted: break
    # Positional fill: generic set_field matched title "Login with URL
    # and user name" and typed username into Base URL (51325230155).
    r=dump(tag+"-davx5-fields"); print("DAVX5 FIELDS",texts(r),flush=True)
    edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
    edits.sort(key=lambda n:center(n)[1])
    print("davx5 edits",len(edits),flush=True)
    vals=[app_url,user or USER,password or PASS]
    for node,val,nm in zip(edits,vals,["url","user","pass"]):
        tap_node(node); time.sleep(0.8); clear_field()
        adb("shell","input","text",str(val).replace(" ","%s")); time.sleep(0.8)
        dump(tag+"-davx5-"+nm)
    hide_kb(); time.sleep(1)
    tap_any([],["Login"],tag+"-davx5-login"); time.sleep(8)
    for i in range(6):
        r=dump(tag+f"-davx5-after{i}"); print("DAVX5 AFTER",texts(r),flush=True)
        flat=" ".join((n.get("text") or "")+(n.get("content-desc") or "") for n in nodes(r))
        if "Login with URL" not in flat: break
        time.sleep(4)
    # Account-name screen -> Create account -> collections
    for i in range(8):
        r=dump(tag+f"-davx5-acct{i}"); print("DAVX5 ACCT",texts(r),flush=True)
        if try_tap([], ["Create account","Create","Next","Finish","Done"], tag+f"-davx5-create{i}"):
            time.sleep(5); continue
        break
    for perm in ("READ_CALENDAR","WRITE_CALENDAR","READ_CONTACTS","WRITE_CONTACTS","GET_ACCOUNTS","POST_NOTIFICATIONS","org.dmfs.permission.READ_TASKS","org.dmfs.permission.WRITE_TASKS"):
        adb("shell","pm","grant","at.bitfire.davdroid",perm if "." in perm[4:] else f"android.permission.{perm}")
    return True
_nc.setup_server_login = _davx5_setup

if __name__ == "__main__":
    run_main(arm)

