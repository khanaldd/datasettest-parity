#!/usr/bin/env python3
"""opentasks-975: description line starting [] and following lines lost.
Buggy 1.2.4, fixed 1.3.0 (#950 rework; maintainer: upcoming release fixes 1.x).
Seed VTODO via CalDAV (harness seed, not agent step), app edit+save, DAVx5 sync.
Check DESCRIPTION via CalDAV GET. Second route: create task in app typing desc."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, mkcalendar, all_ics, delete_matching, put_ics, occ
from davx5_common import setup_davx5, davx5_sync
PORT, PKG = 12972, "org.dmfs.tasks"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE = "Parity checklist task"
DESC = "Line 1\n[]- Line 3\nLine 4\nLine 5"
def _norm(d):
    if d is None: return None
    d = d.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";")
    lines = [ln.rstrip() for ln in d.strip().split("\n")]
    while lines and not lines[0]: lines.pop(0)
    while lines and not lines[-1]: lines.pop()
    return "\n".join(lines)
def seed(seed_task=True):
    c = nc_client(PORT); enable_app(c, "tasks"); occ(PORT, "app:disable", "firstrunwizard")
    mkcalendar(c, USER, "parity975", "Parity975", components="VTODO")
    delete_matching(c, USER, ["parity975"], TITLE)
    if seed_task:
        ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//parity//975//EN\r\n"
               "BEGIN:VTODO\r\nUID:parity975-1\r\nDTSTAMP:20210207T120000Z\r\n"
               f"SUMMARY:{TITLE}\r\nDUE:20261226T120000Z\r\nDESCRIPTION:" + DESC.replace("\n", "\\n") +
               "\r\nSTATUS:NEEDS-ACTION\r\nEND:VTODO\r\nEND:VCALENDAR\r\n")
        put_ics(c, USER, "parity975", "parity975-1", ics)
    return get()
def get():
    c = nc_client(PORT)
    for cal, href, txt in all_ics(c, USER, ["parity975"]):
        if TITLE in txt:
            # unfold continuation lines, extract DESCRIPTION
            unfolded = re.sub(r"\r?\n[ \t]", "", txt)
            m = re.search(r"^DESCRIPTION[^:\r\n]*:([^\r\n]*)", unfolded, re.M)
            raw = m.group(1) if m else None
            print("vtodo desc raw", repr(raw), txt[:700], flush=True)
            return {"description": _norm(raw)}
    return {"description": None}
def open_list(tag):
    for i in range(5):
        r = dump(tag+f"-lists{i}"); print("LISTS", texts(r), flush=True)
        if any("Parity975" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)): break
        swipe("down", tag+f"-lists-refresh{i}"); time.sleep(4)
    r=dump(tag+"-list-open")
    if not any("Parity975" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        raise RuntimeError("gate: Parity975 list not in OpenTasks")
def do_task(tag, second=False):
    open_list(tag)
    if True:  # create-in-app primary (seeded edit crashes buggy list render)
        tap_any(["floating_action_button","quick_add_task"], [], tag+"-new"); time.sleep(2); dump(tag+"-form")
        set_field(["title","name"], ["Title","Name","Task"], TITLE, tag+"-title")
        # list pick if spinner present
        r=dump(tag+"-listcheck")
        if not any((n.get("text") or "")=="Parity975" for n in nodes(r)):
            if try_tap(["task_list_spinner"], [], tag+"-list-spinner"):
                time.sleep(2); try_tap([], ["Parity975"], tag+"-list-pick"); time.sleep(2)
        # description field
        if not try_tap([], ["Description","Add description"], tag+"-desc-open"):
            scroll_desc(tag)
        time.sleep(1); r=dump(tag+"-desc-form"); print("DESC FORM", texts(r), flush=True)
        for ln in DESC.split("\n"):
            r=dump(tag+"-desc-item"); print("DESC ITEM",texts(r)[:16],flush=True)
            if not try_tap(["add_item"], ["Add item"], tag+"-add-item"):
                edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
                edits.sort(key=lambda n:center(n)[1])
                if edits: tap_node(edits[-1])
            time.sleep(1); type_text(ln, tag+"-desc-line"); adb("shell","input","keyevent","KEYCODE_ENTER"); time.sleep(1)
        dump(tag+"-before-save"); hide_kb(); time.sleep(1)
        if not try_tap(["editor_action_save"], ["SAVE","Save"], tag+"-save"):
            back(); time.sleep(2)
        time.sleep(3); dump(tag+"-after-save")
    else:
        # open seeded task, edit, save (reporter: save/sync loses [] line+following)
        for attempt in range(8):
            r=dump(tag+f"-open{attempt}"); print("OPEN",attempt,texts(r)[:14],flush=True)
            flat=" ".join((n.get("text") or "") for n in nodes(r))
            if any((n.get("resource-id") or "").endswith("edit_task") for n in nodes(r)): break
            if TITLE in flat:
                try_tap([], [TITLE], tag+f"-open-task{attempt}"); time.sleep(2); continue
            if "CalDAV" in flat or "Synchronization" in flat:
                launch(PKG, tag+f"-relaunch{attempt}"); time.sleep(3); continue
            if "Parity975" in flat and attempt==0:
                adb("shell","input","tap","270","340"); time.sleep(2); dump(tag+"-due-tab"); time.sleep(2)
                continue
            if "Tasks due" in flat:
                for grp in ("Tomorrow","Today","Next 7 days","Later"):
                    if grp in flat:
                        try_tap([], [grp], tag+f"-expand-{grp}"); time.sleep(2); break
                swipe("up", tag+f"-due-scroll{attempt}"); time.sleep(2); continue
            if "Parity975" in flat and "1 task" in flat:
                try_tap([], ["Parity975"], tag+f"-expand{attempt}"); time.sleep(3); continue
            swipe("down", tag+f"-refresh{attempt}"); time.sleep(4)
        dump(tag+"-detail")
        tap_any(["edit_task"], ["Edit task"], tag+"-edit"); time.sleep(2); r=dump(tag+"-edit-form")
        print("EDIT FORM", texts(r), flush=True)
        # tap description area to focus (save trigger), do not change text
        try_tap([], ["Line 1","Description"], tag+"-desc-tap"); time.sleep(1)
        dump(tag+"-before-save"); hide_kb(); time.sleep(1)
        if not try_tap(["editor_action_save"], ["SAVE","Save"], tag+"-save"):
            back(); time.sleep(2)
        time.sleep(3); dump(tag+"-after-save")
    davx5_sync(tag+"-sync")
    for i in range(6):
        time.sleep(5)
        if get().get("description") is not None: break
def scroll_desc(tag):
    for i in range(5):
        r=dump(tag+f"-desc-scroll{i}")
        if any("escription" in (n.get("text") or "") for n in nodes(r)):
            try_tap([], ["Description","Add description"], tag+"-desc-open2"); return
        swipe("up", tag+f"-desc-swipe{i}"); time.sleep(1)
def arm(apk, tag, second=False):
    before = seed(seed_task=False); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("org.dmfs.permission.READ_TASKS","org.dmfs.permission.WRITE_TASKS"):
        adb("shell","pm","grant",pkg,perm)
    setup_davx5(tag, APP_URL, collections=("Parity975",))
    for perm in ("org.dmfs.permission.READ_TASKS","org.dmfs.permission.WRITE_TASKS",
                 "android.permission.READ_CALENDAR","android.permission.WRITE_CALENDAR",
                 "android.permission.READ_CONTACTS","android.permission.WRITE_CONTACTS"):
        adb("shell","pm","grant","at.bitfire.davdroid",perm)
    # enable Parity975 collection switch if present, then sync
    launch("at.bitfire.davdroid", tag+"-davx5-perm"); time.sleep(3)
    for attempt in range(4):
        r=dump(tag+f"-davx5-coll{attempt}"); print("DAVX5 COLL2", texts(r), flush=True)
        hit=[n for n in nodes(r) if (n.get("text") or "")=="Parity975"]
        if hit:
            cy=center(hit[0])[1]
            sw=[n for n in nodes(r) if n.get("checkable")=="true" and abs(center(n)[1]-cy)<160]
            print("coll switch", [(n.get("checked"),n.get("bounds")) for n in sw], flush=True)
            if sw and sw[0].get("checked")!="true": tap_node(sw[0]); time.sleep(2)
            break
        swipe("up", tag+f"-davx5-scroll{attempt}"); time.sleep(1)
    davx5_sync(tag+"-davx5-sync2")
    launch(pkg, tag); time.sleep(4); dump(tag+"-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
