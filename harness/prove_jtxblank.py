#!/usr/bin/env python3
"""jtx-blank-collection attempt (CONTINUE-3C, NOT PROVEN).
New entry, change collection src->dst before save: buggy leaves blank
entry (server VTODO with empty SUMMARY), fixed/website exactly one
titled in dst, no blank. Steps incl DAVx5 login counted in report."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, mkcalendar, all_ics, ics_field
from teamB_common import davx5_setup, dismiss_anr

PORT, PKG = 13033, "at.techbee.jtx"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
SRC, DST, TITLE = "parity-src", "parity-dst", "Parity blank check"

def seed():
    c = nc_client(PORT)
    if not enable_app(c, "tasks"):
        print("tasks app not enabled; DAV seed continues", flush=True)
    for name in (SRC, DST):
        mkcalendar(c, USER, name, name, components="VTODO")
        for cal, h, ics in list(all_ics(c, USER, [name])):
            print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    return get()

def get():
    c = nc_client(PORT)
    blank = titled_dst = 0; raw = []
    for cal, h, ics in all_ics(c, USER, [SRC, DST]):
        summ = ics_field(ics, "SUMMARY")
        raw.append((cal, h, summ))
        if not summ:
            blank += 1
        if cal == DST and summ and TITLE in summ:
            titled_dst += 1
    print("jtxblank raw", raw, flush=True)
    return {"blank_entries": blank, "titled_in_dst": titled_dst}

def _type_title(tag):
    if not try_tap([], ["Summary"], tag + "-summary"):
        raise RuntimeError("jtx gate: Summary field not found")
    time.sleep(1); type_value(TITLE); time.sleep(1)
    r = dump(tag + "-title-typed"); print("TITLE UI", texts(r), flush=True)
    hide_kb(); time.sleep(1)
    r = dump(tag + "-title-after-kb")
    if exact_nodes(r, "Discard this entry?"):
        try_tap([], ["Cancel"], tag + "-discard-cancel"); time.sleep(1)

def do_task(tag, second=False):
    r = dump(tag + "-home"); print("JTX HOME", texts(r), flush=True)
    for i in range(2):
        r = dump(f"{tag}-probe{i}"); t = " ".join((x[0] or "") for x in texts(r))
        print("JTX POLL", i, texts(r)[:12], flush=True)
        if "CalDAV" in t or "Parity DAV" in t:
            launch(PKG, tag + f"-relaunch{i}"); time.sleep(4); continue
        if exact_nodes(r, "Tasks"):
            try_tap([], ["Tasks"], tag + f"-tasks{i}"); time.sleep(2); continue
        break
    dump(tag + "-tasks")
    tap_any(["fab", "add"], ["New task", "Add task", "Create", "+"],
            tag + "-new")
    time.sleep(3); r = dump(tag + "-editor")
    print("EDITOR UI", texts(r), flush=True)
    swipe("down", tag + "-editor-top"); time.sleep(1)
    r = dump(tag + "-editor2"); print("EDITOR2 UI", texts(r), flush=True)
    def change_collection(target=DST):
        swipe("down", tag + "-coll-top"); time.sleep(1)
        r = dump(tag + "-coll-probe")
        print("COLL PROBE", texts(r), flush=True)
        if not try_tap([], [SRC, "parity-src", "Local"],
                       tag + "-coll-open"):
            dump(tag + "-coll-miss"); return False
        time.sleep(2); dump(tag + "-collections")
        ok = try_tap([], [target], tag + "-pick-" + target)
        time.sleep(2); dump(tag + "-after-coll")
        return ok
    if second:
        _type_title(tag)
        change_collection(SRC)
        change_collection(DST)
    else:
        change_collection(SRC)
        _type_title(tag)
        dump(tag + "-titled")
        change_collection(DST)
    r = dump(tag + "-before-save")
    print("BEFORE SAVE UI", texts(r), flush=True)
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")
    # trigger sync: pull refresh + wait, poll server
    swipe("down", tag + "-refresh"); time.sleep(5)
    for i in range(6):
        state = get(); print("sync poll", i, state, flush=True)
        if state["titled_in_dst"] or state["blank_entries"]:
            break
        time.sleep(10); swipe("down", f"{tag}-refresh{i}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    comp = os.environ.get("COMPANION_APK", "")
    if comp and not os.path.exists(comp):
        comp = ""
    pkg = install_discover(apk, tag, PKG)
    if comp:
        install_discover(comp, tag + "-davx5", "at.bitfire.davdroid")
        launch("at.bitfire.davdroid", tag + "-davx5")
        davx5_setup(tag + "-davx5", APP_URL + "/remote.php/dav",
                    collections=(SRC, DST))
    else:
        print("COMPANION GATE: DAVx5 not set", flush=True)
    launch(pkg, tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
