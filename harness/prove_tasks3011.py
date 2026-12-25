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

def tap_exact(tag, labels):
    r = dump(tag + "-probe")
    for lab in labels:
        hit = exact_nodes(r, lab)
        if hit:
            print("tap_exact", tag, lab, hit[0].get("bounds"), flush=True)
            tap_node(hit[0]); time.sleep(2); return True
    print("tap_exact miss", tag, labels, "ui=", texts(r), flush=True)
    return False

def onboard(tag):
    for i in range(6):
        r = dump(f"{tag}-onboard{i}")
        print("ONBOARD", i, texts(r), flush=True)
        if exact_nodes(r, "My Tasks") or exact_nodes(r, "Create new task"):
            return
        if exact_nodes(r, "Continue without sync"):
            tap_exact(tag + "-cont", ["Continue without sync"]); continue
        if exact_nodes(r, "Next"):
            tap_exact(tag + "-next", ["Next"]); continue
        if exact_nodes(r, "Add account"):
            # DAVx5 account already exists; continue without sync is
            # the row below, handled above. Wait for it.
            time.sleep(3); continue
        time.sleep(2)

def save_form(tag, title, new_tag=None):
    r = dump(tag + "-before-save")
    print("TASKS BEFORE SAVE", texts(r), flush=True)
    if not exact_nodes(r, title):
        swipe("down", tag + "-presave-top")
        r = dump(tag + "-before-save2")
        print("TASKS BEFORE SAVE2", texts(r), flush=True)
    if not exact_nodes(r, title) and not (
            exact_nodes(r, "Save") and new_tag and exact_nodes(r, new_tag)):
        raise RuntimeError(f"tasks pre-save title gate ui={texts(r)}")
    dump(tag + "-before-save-shot")
    if not tap_exact(tag + "-save", ["Save"]):
        adb("shell", "input", "tap", "74", "212"); time.sleep(2)
    time.sleep(3); r = dump(tag + "-after-save")
    print("TASKS AFTER SAVE", texts(r), flush=True)

def add_tag(tag, title, new_tag, second=False):
    for i in range(4):
        if tap_exact(f"{tag}-tags-open{i}", ["Add tags", "Tags"]):
            break
        swipe("up", f"{tag}-tags-scroll{i}")
    r = dump(tag + "-tags"); print("TASKS TAGS", texts(r), flush=True)
    if exact_nodes(r, title) and exact_nodes(r, "Add tags"):
        raise RuntimeError(f"tasks tag picker did not open ui={texts(r)}")
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("TAG EDITS", [(n.get("text"), n.get("bounds")) for n in edits],
          flush=True)
    if edits:
        tap_node(edits[0]); time.sleep(1)
    type_value(new_tag); time.sleep(1.5)
    r = dump(tag + "-tag-typed"); print("TASKS TAG TYPED", texts(r), flush=True)
    if second:
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(2)
    else:
        done = False
        for lab in [f'Create new tag "{new_tag}"',
                    f'Create tag "{new_tag}"', "Create new tag",
                    "Create tag", "Create", "Add tag", new_tag]:
            rr = dump(tag + "-tag-confirm-probe")
            hit = exact_nodes(rr, lab)
            hit = [n for n in hit if "EditText" not in n.get("class", "")]
            if hit:
                print("tag confirm via", lab, hit[0].get("bounds"), flush=True)
                tap_node(hit[0]); time.sleep(2); done = True; break
        if not done:
            print("tag confirm: no create row, pressing enter", flush=True)
            adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(2)
    r = dump(tag + "-tag-done")
    print("TASKS TAG DONE", texts(r), flush=True)
    for i in range(4):
        r = dump(f"{tag}-back-form{i}")
        print("BACK FORM", i, texts(r), flush=True)
        if exact_nodes(r, title):
            break
        if exact_nodes(r, "Save") and exact_nodes(r, new_tag):
            break
        if exact_nodes(r, "Keep editing"):
            tap_exact(tag + "-keep", ["Keep editing"]); continue
        if exact_nodes(r, "Done"):
            tap_exact(tag + "-picker-done", ["Done"]); continue
        back(); time.sleep(2)

def create_task(tag, title, desc, new_tag, second=False):
    # Report route: add a new tag to an EXISTING task. Create+save
    # first (t1 no description, t2 with description), reopen, add
    # tag, save. Create-with-tag produced right data on buggy
    # 15.7.2 (explore 51746638013), so it is not the bug route.
    onboard(tag)
    r = dump(tag + "-list"); print("TASKS LIST", texts(r), flush=True)
    if not tap_exact(tag + "-add", ["Create new task"]):
        adb("shell", "input", "tap", "955", "2225"); time.sleep(2)
    r = dump(tag + "-form"); print("TASKS FORM", texts(r), flush=True)
    if not exact_nodes(r, COLL):
        # Default-list flake (explore 51753368651): select parity3011
        if tap_exact(tag + "-list-row", ["Default list"]):
            r = dump(tag + "-list-picker")
            print("TASKS LIST PICKER", texts(r), flush=True)
            tap_exact(tag + "-list-pick", [COLL])
            r = dump(tag + "-form2")
            print("TASKS FORM2", texts(r), flush=True)
    if not exact_nodes(dump(tag + "-form-gate"), COLL):
        raise RuntimeError(f"tasks list gate {COLL} not selected")
    hit = [n for n in exact_nodes(r, "Task name")
           if "EditText" in n.get("class", "")]
    if hit:
        tap_node(hit[0]); time.sleep(1); type_value(title)
    else:
        set_field([], ["Task name"], title, tag + "-title")
    hide_kb(); r = dump(tag + "-title-typed")
    print("TASKS TITLE", texts(r), flush=True)
    if not exact_nodes(r, title):
        raise RuntimeError(f"tasks title gate {title} ui={texts(r)}")
    if False and desc:
        for i in range(4):
            r = dump(f"{tag}-desc-probe{i}")
            print("DESC PROBE", i, texts(r), flush=True)
            cand = [n for n in nodes(r)
                    if "description" in ((n.get("text") or "") + " " +
                    (n.get("content-desc") or "")).lower()
                    or (n.get("text") or "") in ("Notes", "Add notes")]
            if cand:
                tap_node(cand[0]); time.sleep(2)
                r = dump(tag + "-desc-open")
                print("DESC OPEN", texts(r), flush=True)
                edits = [n for n in nodes(r)
                         if "EditText" in n.get("class", "")
                         and title not in (n.get("text") or "")]
                if edits:
                    tap_node(edits[-1]); time.sleep(1)
                type_value(desc); hide_kb()
                break
            swipe("up", f"{tag}-desc-scroll{i}")
        r = dump(tag + "-desc-typed")
        print("TASKS DESC", texts(r), flush=True)
        for i in range(3):
            if exact_nodes(dump(f"{tag}-top{i}"), "Add tags"):
                break
            swipe("down", f"{tag}-scroll-top{i}")
    save_form(tag + "-create", title)
    # reopen existing task from list, add new tag, save
    if not tap_exact(tag + "-reopen", [title]):
        raise RuntimeError(f"tasks reopen gate {title}")
    r = dump(tag + "-edit-form"); print("TASKS EDIT FORM", texts(r), flush=True)
    if desc:
        # description added in same edit as tag (report: with
        # description the tag propagates; explore 51749873326
        # desc-at-create + tag-at-edit gave cats None for both)
        for i in range(4):
            r = dump(f"{tag}-edit-desc-probe{i}")
            print("EDIT DESC PROBE", i, texts(r), flush=True)
            cand = [n for n in nodes(r)
                    if "description" in ((n.get("text") or "") + " " +
                    (n.get("content-desc") or "")).lower()
                    or (n.get("text") or "") in ("Notes", "Add notes")]
            if cand:
                tap_node(cand[0]); time.sleep(2)
                r = dump(tag + "-edit-desc-open")
                print("EDIT DESC OPEN", texts(r), flush=True)
                edits = [n for n in nodes(r)
                         if "EditText" in n.get("class", "")
                         and title not in (n.get("text") or "")]
                if edits:
                    tap_node(edits[-1]); time.sleep(1)
                type_value(desc); hide_kb()
                break
            swipe("up", f"{tag}-edit-desc-scroll{i}")
        for i in range(3):
            if exact_nodes(dump(f"{tag}-edit-top{i}"), "Add tags"):
                break
            swipe("down", f"{tag}-edit-scroll-top{i}")
    add_tag(tag + "-edit", title, new_tag, second=second)
    save_form(tag + "-edit", title, new_tag)

def do_task(tag, second=False):
    onboard(tag)
    create_task(tag + "-t1", T1, None, TAG1, second=second)
    create_task(tag + "-t2", T2, "Parity description two", TAG2,
                second=second)
    # DAVx5 syncs on change; poll server end-state (no UI sync:
    # explore davx5 relaunch landed on its welcome screen and burned
    # minutes; the created task still reached the server).
    for i in range(12):
        state = get(); print("poll", i, state, flush=True)
        if state.get("task1_categories") and state.get("task2_categories"):
            break
        if i == 5:
            # nudge: relaunch Tasks (triggers provider sync check)
            launch(PKG, tag + "-nudge"); time.sleep(3)
        time.sleep(10)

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
