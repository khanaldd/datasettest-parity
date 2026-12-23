#!/usr/bin/env python3
"""tasks-1407 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 8.
Copy parent (+2 subtasks) in List1, move copy to List2, sync: buggy copied
subtasks lack RELATED-TO;RELTYPE=PARENT, fixed/website carry copied UID."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import (nc_client, ensure_user, enable_app, mkcalendar,
                       all_ics, delete_matching, dav, ics_field)

PORT = 12813
APP_URL = f"http://10.0.2.2:{PORT}"
PARENT = "parity-parent-1407@parity.local"
CALS = ["list-1", "list-2"]

def vtodo(uid, summary, parent=None):
    rel = f"RELATED-TO;RELTYPE=PARENT:{parent}\r\n" if parent else ""
    return ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Parity//EN\r\n"
            f"BEGIN:VTODO\r\nUID:{uid}\r\nSUMMARY:{summary}\r\n{rel}"
            "STATUS:NEEDS-ACTION\r\nEND:VTODO\r\nEND:VCALENDAR\r\n").encode()

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); enable_app(c, "tasks")
    cu = nc_client(PORT)
    for name, disp in zip(CALS, ["List 1", "List 2"]):
        mkcalendar(cu, USER, name, disp, components="VTODO")
    delete_matching(cu, USER, CALS, "Parity")
    for fn, body in [("parent.ics", vtodo(PARENT, "Parity parent")),
                     ("sub1.ics", vtodo("parity-sub1-1407@parity.local",
                                        "Parity sub 1", PARENT)),
                     ("sub2.ics", vtodo("parity-sub2-1407@parity.local",
                                        "Parity sub 2", PARENT))]:
        print("seed", fn, dav(cu, "PUT",
              f"/remote.php/dav/calendars/{USER}/list-1/{fn}",
              body, ctype="text/calendar")[0], flush=True)
    return get()

def get():
    cu = nc_client(PORT)
    rows = []
    for cal, href, txt in all_ics(cu, USER, CALS):
        if "Parity" in txt:
            rows.append({"cal": cal, "UID": ics_field(txt, "UID"),
                         "SUMMARY": ics_field(txt, "SUMMARY"),
                         "RELATED-TO": re.findall(r"RELATED-TO[^:]*:(.+)", txt)})
    print("parity tasks", rows, flush=True)
    return {"tasks": rows}

def do_task(tag, second=False):
    tap_any([], ["List 1"], tag + "-list1"); time.sleep(2); dump(tag + "-list1-open")
    long_press_text("Parity parent", tag + "-parent-lp")
    tap_any([], ["Copy", "Duplicate"], tag + "-copy"); time.sleep(3)
    dump(tag + "-copied")
    long_press_text("Parity parent", tag + "-copy-lp")
    tap_any([], ["Move"], tag + "-move"); time.sleep(2); dump(tag + "-move-dialog")
    dump(tag + "-before-save")
    tap_any([], ["List 2"], tag + "-pick-list2"); time.sleep(3)
    dump(tag + "-after-save")
    try_tap([], ["Sync", "Refresh"], tag + "-sync"); time.sleep(6)
    dump(tag + "-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "org.tasks")
    launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
