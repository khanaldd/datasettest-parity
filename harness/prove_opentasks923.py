#!/usr/bin/env python3
"""opentasks-923 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B ~11.
Bug: completed time set 20:00 Europe/Berlin (CEST) syncs as 22:00 Berlin
(20:00Z). Right: 18:00Z. Companion DAVx5 4.4.3.2-ose (COMPANION_APK) same
both arms; OpenTasks org.dmfs.tasks is editor only.
Seed: NC31 + Tasks web 0.17.0 gate, MKCALENDAR parity923 VTODO, delete prior.
Fixed CEST date: 2026-07-15 (device TZ must be Europe/Berlin - gate printed).
Check: CalDAV GET VTODO COMPLETED/DTSTART."""
import os, sys, time, re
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
from nc_common import (nc_client, enable_app, mkcalendar, all_ics,
                       delete_matching, ics_field, companion_login)

PORT, PKG = 12606, "org.dmfs.tasks"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE, DATE = "Parity completed task", "2026-07-15"

def seed():
    c = nc_client(PORT); enable_app(c, "tasks")
    mkcalendar(c, USER, "parity923", "Parity923", components="VTODO")
    delete_matching(c, USER, ["parity923"], TITLE)
    print("TZ gate: device must be Europe/Berlin, date", DATE, flush=True)
    return get()

def get():
    c = nc_client(PORT)
    for cal, href, txt in all_ics(c, USER, ["parity923"]):
        if TITLE in txt:
            raw = ics_field(txt, "COMPLETED") or ""
            print("vtodo raw", raw, ics_field(txt, "DTSTART"),
                  ics_field(txt, "STATUS"), txt[:800], flush=True)
            m = re.search(r"T(\d{2}):?(\d{2})", raw)
            if not m: return {"completed": raw or None}
            hh = int(m.group(1))
            # Normalize: July CEST = UTC+2. Z form is UTC; TZID/floating
            # form is Berlin local. Canonical string matches case.json.
            if raw.rstrip().endswith("Z"):
                utc, ber = hh, (hh + 2) % 24
            else:
                ber, utc = hh, (hh - 2) % 24
            return {"completed": f"{utc:02d}:{m.group(2)}Z ({ber:02d}:{m.group(2)} Berlin)"}
    return {"completed": None}

def set_datetime(tag, field_labels, typed_date, typed_time):
    tap_any([], field_labels, tag + "-open"); time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER", texts(r), flush=True)
    for val, labs in [(typed_date, ["Date"]), (typed_time, ["Time"])]:
        try: set_field(["date", "time"], labs, val, tag + "-" + labs[0].lower())
        except Exception as e: print("picker field miss", val, e, flush=True)
    dump(tag + "-before-picker-done")
    try_tap([], ["OK", "Done", "Set"], tag + "-picker-done"); time.sleep(1.5)
    dump(tag + "-picked")

def do_task(tag, second=False):
    for i in range(4):
        r=dump(tag+f"-lists{i}"); print("LISTS",texts(r),flush=True)
        if any("Parity923" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)): break
        swipe("down",tag+f"-lists-refresh{i}"); time.sleep(4)
    if not try_tap([], ["Parity923"], tag+"-open-list"):
        raise RuntimeError("gate: Parity923 list not in OpenTasks (DAVx5 collection not enabled/synced)")
    time.sleep(2); dump(tag+"-list-open")
    if second:
        # Alt route: quick-add dialog -> SAVE AND CONTINUE -> full editor
        tap_any(["quick_add_task"], [], tag + "-new-quick"); time.sleep(2)
        dump(tag + "-quick-form")
        set_field(["title", "name"], ["Title", "Name", "Task"], TITLE, tag + "-title")
        tap_any([], ["SAVE AND CONTINUE"], tag + "-save-continue"); time.sleep(2)
    else:
        tap_any(["floating_action_button"], [], tag + "-new"); time.sleep(2)
        dump(tag + "-form")
        if try_tap([], ["SAVE AND CONTINUE"], tag + "-save-continue"):
            time.sleep(2)
        set_field(["title", "name"], ["Title", "Name", "Task"], TITLE, tag + "-title")
    hide_kb(); time.sleep(1)
    for _i in range(3):
        r=dump(tag+f"-editor{_i}"); print("EDITOR",_i,texts(r),flush=True)
        swipe("up",tag+f"-editor-scroll{_i}"); time.sleep(1)
    swipe("down",tag+"-editor-top"); time.sleep(1); swipe("down",tag+"-editor-top2")
    set_datetime(tag + "-start", ["Start", "Beginning", "Starts"], DATE, "19:00")
    hide_kb(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Create"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    tap_any([], [TITLE], tag + "-open"); time.sleep(2); dump(tag + "-detail")
    try_tap(["edit"], ["Edit"], tag + "-edit"); time.sleep(2); dump(tag + "-edit-form")
    set_datetime(tag + "-completed",
                 ["Ending", "Completed", "Completion", "End", "Due"], DATE, "20:00")
    hide_kb(); dump(tag + "-before-save2")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save2")
    time.sleep(3); dump(tag + "-after-save2")
    sync_davx5(tag)

def sync_davx5(tag):
    # force companion sync via broadcast/activity attempts, then wait+poll get()
    adb("shell", "am", "broadcast", "-a", "android.intent.action.SYNC",
        "-p", "at.bitfire.davdroid")
    launch("at.bitfire.davdroid", tag + "-davx5")
    # Exact desc only: substring "Sync" matched the collection switch
    # "synchronize this collection" and toggled it OFF (51715142340).
    try_tap([], ["Synchronize now"], tag + "-davx5-sync")
    for i in range(12):
        time.sleep(5)
        if get().get("completed"): break
    dump(tag + "-davx5-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    if not companion_login(tag, PORT, pkg="at.bitfire.davdroid"):
        print("COMPANION GATE: DAVx5 COMPANION_APK required", flush=True)
    adb("shell", "settings", "put", "global", "time_zone", "Europe/Berlin")
    # Permissions already granted via pm grant in setup (51715142340:
    # "All permissions granted / Task sync possible"); Manage-permissions
    # loop only wasted time. Enable collection switch if off, then sync.
    _r=dump(tag+"-davx5-coll"); print("COLLECTIONS",texts(_r),flush=True)
    _hit=[n for n in nodes(_r) if (n.get("text") or "")=="Parity923"]
    if not _hit:
        raise RuntimeError(f"gate: Parity923 collection not in DAVx5 ui={texts(_r)}")
    _cy=center(_hit[0])[1]
    _sw=[n for n in nodes(_r) if (n.get("content-desc") or "")=="synchronize this collection"
         and abs(center(n)[1]-_cy)<120]
    print("collection switch", [(n.get("checked"),n.get("bounds")) for n in _sw], flush=True)
    if _sw and _sw[0].get("checked")!="true":
        tap_node(_sw[0]); time.sleep(2); print("enabled Parity923",flush=True)
    dump(tag+"-davx5-coll-on")
    try_tap([], ["Synchronize now"], tag+"-davx5-sync0"); time.sleep(10)
    launch(pkg, tag)
    time.sleep(4); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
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

