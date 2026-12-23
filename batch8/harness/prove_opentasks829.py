#!/usr/bin/env python3
"""opentasks-829 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 7.
Move task List1->List2 (OpenTasks editor + DAVx5 sync): buggy task in BOTH
lists after sync, fixed/website only List2. Poll end-state ~2min."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, dav)

PORT = 12802
APP_URL = f"http://10.0.2.2:{PORT}"
TITLE, UID = "Parity task 829", "parity-829@parity.local"
CALS = ["list-1", "list-2"]

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); enable_app(c, "tasks")
    cu = nc_client(PORT)
    for name, disp in zip(CALS, ["List 1", "List 2"]):
        mkcalendar(cu, USER, name, disp, components="VTODO")
    delete_matching(cu, USER, CALS, UID)
    body = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//EN\r\n"
            "BEGIN:VTODO\r\nUID:%s\r\nSUMMARY:%s\r\nSTATUS:NEEDS-ACTION\r\n"
            "END:VTODO\r\nEND:VCALENDAR\r\n" % (UID, TITLE)).encode()
    print("seed put", dav(cu, "PUT",
          f"/remote.php/dav/calendars/{USER}/list-1/parity829.ics",
          body, ctype="text/calendar")[0], flush=True)
    return get()

def get():
    cu = nc_client(PORT)
    where = [cal for cal, href, txt in all_ics(cu, USER, CALS) if UID in txt]
    print("task in lists", where, flush=True)
    return {"task_lists": where}

def companion(tag):
    apk = os.environ.get("COMPANION_APK", "")
    if not apk:
        raise RuntimeError("companion gate: COMPANION_APK=DAVx5 4.4.3.2-ose")
    install_discover(apk, tag + "-davx5", "at.bitfire.davdroid")
    launch("at.bitfire.davdroid", tag + "-davx5")
    setup_server_login(tag + "-davx5", APP_URL)
    time.sleep(5); dump(tag + "-davx5-ready")

def sync(tag):
    launch("at.bitfire.davdroid", tag + "-sync")
    try_tap([], ["Sync now", "Synchronize", "Sync"], tag + "-sync-tap")
    time.sleep(8); dump(tag + "-synced")

def do_task(tag, second=False):
    sync(tag + "-pre")
    launch("org.dmfs.tasks", tag + "-app2")
    tap_any([], ["List 1"], tag + "-list1"); time.sleep(2); dump(tag + "-list1-open")
    tap_any([], [TITLE], tag + "-task"); time.sleep(2); dump(tag + "-task-open")
    try_tap([], ["Edit"], tag + "-edit"); time.sleep(2); dump(tag + "-editor")
    tap_any([], ["List 1"], tag + "-list-selector"); time.sleep(2)
    dump(tag + "-before-save")
    tap_any([], ["List 2"], tag + "-pick-list2"); time.sleep(1)
    tap_any(["save", "done"], ["Save", "Done", "OK"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    sync(tag + "-post")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    companion(tag)
    pkg = install_discover(apk, tag, "org.dmfs.tasks")
    launch(pkg, tag); time.sleep(3); dump(tag + "-ready")
    do_task(tag, second=second)
    after = get()
    for i in range(12):  # restore timing ~1min; poll end-state
        if after["task_lists"] == ["list-1", "list-2"] or i == 11:
            break
        time.sleep(10); sync(tag + f"-poll{i}"); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
