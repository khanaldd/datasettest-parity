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
                       delete_matching, ics_field, companion_login, dav, cal_path)

PORT, PKG = 12606, "org.dmfs.tasks"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE, DATE = "Parity completed task", "2026-07-15"

def seed():
    c = nc_client(PORT); enable_app(c, "tasks")
    mkcalendar(c, USER, "parity923", "Parity923", components="VTODO")
    # Color null -> ViewTaskFragment ColorFieldAdapter NPE crash on
    # opening task (51750517152 logcat). Set calendar color.
    _body=(b'<?xml version="1.0"?><d:propertyupdate xmlns:d="DAV:" '
           b'xmlns:a="http://apple.com/ns/ical/"><d:set><d:prop>'
           b'<a:calendar-color>#FF0000FF</a:calendar-color>'
           b'</d:prop></d:set></d:propertyupdate>')
    print("proppatch color", dav(c,"PROPPATCH",cal_path(USER,"parity923"),_body), flush=True)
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


MONTHS={m:i+1 for i,m in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])}

def scroll_to(tag, section):
    for i in range(6):
        r=dump(tag+f"-scroll{i}")
        hit=[n for n in nodes(r) if (n.get("text") or "")==section]
        if hit and center(hit[0])[1]<2000:
            print("section",section,"at",center(hit[0]),flush=True); return r,hit[0]
        swipe("up",tag+f"-swipe{i}"); time.sleep(1)
    raise RuntimeError(f"section {section} not found")

def field_button(tag, section, kind):
    r,title=scroll_to(tag,section)
    ty=center(title)[1]
    rid="task_date_picker" if kind=="date" else "task_time_picker"
    cands=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("/"+rid)
           and 0<center(n)[1]-ty<320]
    print(section,kind,[(n.get("text"),n.get("bounds")) for n in cands],flush=True)
    if not cands: raise RuntimeError(f"no {kind} button for {section}")
    return cands[0]

def set_date(tag, section, y=2026, m=7, d=15):
    tap_node(field_button(tag,section,"date")); time.sleep(2)
    r=dump(tag+"-datepicker"); print("DATEPICKER",texts(r)[:8],flush=True)
    hdr=[n.get("text") or "" for n in nodes(r)
         if (n.get("resource-id") or "").endswith("date_picker_header_date")]
    yr=[n.get("text") or "" for n in nodes(r)
        if (n.get("resource-id") or "").endswith("date_picker_header_year")]
    cur_m=next((MONTHS[k] for k in MONTHS if hdr and k in hdr[0]),None)
    cur_y=int(yr[0]) if yr and yr[0].isdigit() else y
    print("picker at",hdr,yr,"target",y,m,d,flush=True)
    if cur_m:
        diff=(y-cur_y)*12+(m-cur_m)
        btn="Previous month" if diff<0 else "Next month"
        for i in range(abs(diff)):
            rr=dump(tag+f"-month{i}")
            hit=[n for n in nodes(rr) if (n.get("content-desc") or "")==btn]
            if not hit: raise RuntimeError("no month nav "+btn)
            tap_node(hit[0]); time.sleep(0.8)
    r=dump(tag+"-datepicker2"); print("DATEPICKER2",texts(r)[:8],flush=True)
    import calendar as _cal
    desc=f"{d:02d} {_cal.month_name[m]} {y}"
    hit=[n for n in nodes(r) if (n.get("content-desc") or "")==desc]
    if not hit:
        hit=[n for n in nodes(r) if (n.get("text") or "")==str(d)
             and n.get("clickable")=="true"]
    if not hit: raise RuntimeError(f"day {desc} not in picker {texts(r)}")
    tap_node(hit[0]); time.sleep(1)
    tap_any([],["OK"],tag+"-date-ok"); time.sleep(1.5)
    dump(tag+"-date-set")


def set_time(tag, section, hh, mm=0):
    tap_node(field_button(tag,section,"time")); time.sleep(2)
    r=dump(tag+"-timepicker"); print("TIMEPICKER",texts(r),flush=True)
    # Radial picker (text-input clear_field zeroed hour, 51719171401):
    # hour helpers carry content-desc = numeral; tap h12, then minute
    # helper, then AM/PM radio.
    h12=hh%12 or 12
    hit=[n for n in nodes(r) if (n.get("content-desc") or "")==str(h12)]
    print("radial hour",h12,[(n.get("bounds")) for n in hit],flush=True)
    if not hit: raise RuntimeError(f"radial hour {h12} not found {texts(r)}")
    tap_node(hit[0]); time.sleep(1.5)
    r=dump(tag+"-timepicker-min"); print("TIMEPICKER MIN",texts(r),flush=True)
    hit=[n for n in nodes(r) if (n.get("content-desc") or "")==str(mm)]
    print("radial minute",mm,[(n.get("bounds")) for n in hit],flush=True)
    if hit: tap_node(hit[0]); time.sleep(1)
    want="PM" if hh>=12 else "AM"
    r=dump(tag+"-timepicker-ampm"); print("TIMEPICKER AMPM",texts(r)[:10],flush=True)
    hit=[n for n in nodes(r) if (n.get("text") or "")==want]
    if hit: tap_node(hit[0]); time.sleep(0.8)
    dump(tag+"-before-time-ok")
    tap_any([],["OK"],tag+"-time-ok"); time.sleep(1.5)
    r=dump(tag+"-time-set"); print("TIME SET",section,texts(r)[:14],flush=True)

def pick_list(tag):
    r=dump(tag+"-listcheck"); print("LISTCHECK",texts(r)[:6],flush=True)
    if any((n.get("text") or "")=="Parity923" for n in nodes(r)):
        print("already Parity923 list",flush=True); return
    tap_any(["task_list_spinner"],[],tag+"-list-spinner"); time.sleep(2)
    r=dump(tag+"-list-picker"); print("LIST PICKER",texts(r),flush=True)
    tap_any([],["Parity923"],tag+"-list-pick"); time.sleep(2)
    r=dump(tag+"-list-picked"); print("LIST PICKED",texts(r)[:6],flush=True)
    if not any((n.get("text") or "")=="Parity923" for n in nodes(r)):
        raise RuntimeError("gate: editor list not Parity923 after pick")

def pick_tz(tag):
    try:
        r,title=scroll_to(tag,"TIME ZONE")
    except RuntimeError:
        # second-route quick-add editor may not expose TIME ZONE
        # section (51753649117); device TZ is Berlin and default
        # task TZ was Brussels GMT+01 in explore, proceed.
        print("TZ section absent, proceeding",tag,flush=True); return
    cur=[n.get("text") for n in nodes(r) if "GMT" in (n.get("text") or "")]
    print("TZ current",cur,flush=True)
    if cur and ("Berlin" in cur[0] or "Central European" in cur[0]
                or "GMT+01:00" in cur[0]):
        print("TZ accepted (CET/CEST zone)",cur,flush=True); return
    ty=center(title)[1]
    sp=[n for n in nodes(r) if (n.get("resource-id") or "").endswith("integer_choices_spinner")
        and 0<center(n)[1]-ty<320]
    if not sp: raise RuntimeError("no TZ spinner")
    tap_node(sp[0]); time.sleep(2)
    for i in range(14):
        r=dump(tag+f"-tz-list{i}"); print("TZ LIST",i,texts(r)[:20],flush=True)
        hit=[n for n in nodes(r) if "Berlin" in (n.get("text") or "")
             or "Central European" in (n.get("text") or "")]
        if hit:
            tap_node(hit[0]); time.sleep(2); dump(tag+"-tz-picked"); return
        swipe("up",tag+f"-tz-scroll{i}"); time.sleep(1)
    raise RuntimeError("gate: Berlin/Central European TZ not found in spinner")

def do_task(tag, second=False):
    for i in range(4):
        r=dump(tag+f"-lists{i}"); print("LISTS",texts(r),flush=True)
        if any("Parity923" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)): break
        swipe("down",tag+f"-lists-refresh{i}"); time.sleep(4)
    if not try_tap([], ["Parity923"], tag+"-open-list"):
        raise RuntimeError("gate: Parity923 list not in OpenTasks (DAVx5 collection not enabled/synced)")
    time.sleep(2); dump(tag+"-list-open")
    if second:
        tap_any(["quick_add_task"], [], tag + "-new-quick"); time.sleep(2)
        dump(tag + "-quick-form")
        set_field(["title", "name"], ["Title", "Name", "Task"], TITLE, tag + "-title")
        hide_kb(); time.sleep(1)
        tap_any(["button2"], ["SAVE AND CONTINUE"], tag + "-save-continue"); time.sleep(3)
        # SAVE AND CONTINUE returned to lists in full 51755115499;
        # open saved task -> Edit to reach editor (color fix applied).
        for attempt in range(8):
            r=dump(tag+f"-open{attempt}"); print("OPEN2",attempt,texts(r)[:10],flush=True)
            flat=" ".join((n.get("text") or "") for n in nodes(r))
            if any((n.get("resource-id") or "").endswith("editor_action_save")
                   for n in nodes(r)) and TITLE in flat:
                break
            if "keeps stopping" in flat:
                try_tap([],["Close app"],tag+f"-close{attempt}"); time.sleep(2)
                launch(PKG,tag+f"-relaunch{attempt}"); time.sleep(3); continue
            if "Add task" in flat:
                hide_kb(); time.sleep(1)
                tap_any(["button2"],["SAVE AND CONTINUE"],tag+f"-save-cont{attempt}")
                time.sleep(3); continue
            if try_tap(["edit_task"],["Edit task","Edit"],tag+f"-edit{attempt}"):
                time.sleep(3); continue
            if TITLE in flat:
                try_tap([],[TITLE],tag+f"-tap-title{attempt}"); time.sleep(3); continue
            if "Parity923" in flat:
                try_tap([],["Parity923"],tag+f"-expand{attempt}"); time.sleep(2); continue
            launch(PKG,tag+f"-relaunch{attempt}"); time.sleep(3)
        else:
            raise RuntimeError("gate: second-route editor not opened")
    else:
        tap_any(["floating_action_button"], [], tag + "-new"); time.sleep(2)
        dump(tag + "-form")
        set_field(["title", "name"], ["Title", "Name", "Task"], TITLE, tag + "-title")
    hide_kb(); time.sleep(1)
    pick_list(tag)
    pick_tz(tag)
    set_date(tag+"-start","START")
    set_time(tag+"-start","START",19,0)
    # Reopen routes crash on emulator (detail tap 51730339250,
    # long-press 51745256847/51748894551, EDIT intent 51736538148).
    # Create-all-at-once "right value" runs 51723348429/51728086008
    # used pack APK vc80100 = actually 1.3.0 fixed; with true buggy
    # 1.2.4 vc78500 the same editor route may save wrong. Primary:
    # set COMPLETED in create editor, then SAVE once.
    # Second route: quick-add SAVE AND CONTINUE already saved the
    # task, then set START+COMPLETED in continued editor, SAVE.
    set_date(tag+"-completed","COMPLETED")
    set_time(tag+"-completed","COMPLETED",20,0)
    dump(tag + "-before-save")
    tap_any(["editor_action_save"], ["SAVE"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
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
    # Device TZ must really be Berlin (reporter condition; task-TZ
    # spinner alone gave right value on buggy 51723348429).
    # setprop alone stayed Etc/UTC; IAlarmManager.setTimeZone via
    # service call alarm 3 is the platform route.
    print("tz set", adb("shell","service","call","alarm","3","s16","Europe/Berlin").stdout, flush=True)
    adb("shell", "settings", "put", "global", "time_zone", "Europe/Berlin")
    adb("shell", "setprop", "persist.sys.timezone", "Europe/Berlin")
    adb("shell", "am", "broadcast", "-a", "android.intent.action.TIMEZONE_CHANGED")
    time.sleep(2)
    print("device tz", adb("shell","getprop","persist.sys.timezone").stdout,
          adb("shell","date").stdout, flush=True)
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

