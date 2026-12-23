#!/usr/bin/env python3
"""owncloud-4222 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 14 actions.
CLASS CAVEAT (pack): wrong = missing copy object (copy rejected
INVALID_COPY_INTO_DESCENDANT), not wrong field. Goal: copy extensionless
'parity-notes' in same folder, rename copy, move to Archive 4222.
Seed/reset each arm via WebDAV as made-up admin: delete+recreate folder tree."""
import os, sys, time, base64
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12304, "com.owncloud.android"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
ROOT = f"/remote.php/dav/files/{USER}/Parity%20Files%204222"
_c = None

def client():
    global _c
    if _c:
        return _c
    c = Client(BASE); wait_health(c, "/status.php", want=(200,))
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{USER}:{PASS}".encode()).decode()
    _c = c
    return c

def seed():
    c = client()
    c.req("DELETE", ROOT)
    for p in [ROOT, ROOT + "/Archive%204222"]:
        print("mkcol", p, c.req("MKCOL", p)[0], flush=True)
    print("put", c.req("PUT", ROOT + "/parity-notes",
          b"parity notes content 4222\n", {"Content-Type": "text/plain"})[0], flush=True)
    return get()

def get():
    c = client()
    code, txt = c.req("PROPFIND", ROOT + "/Archive%204222",
                      headers={"Depth": "1", "Content-Type": "application/xml"},
                      body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                           b"<d:prop><d:displayname/><d:getcontentlength/></d:prop>"
                           b"</d:propfind>")
    present = "parity-notes-copy" in txt
    print("propfind archive", code, "copy present", present, flush=True)
    return {"copy_present": bool(present),
            "copy_path": "Archive 4222/parity-notes-copy"}

def menu_action(tag, item, action):
    long_press_text(item, tag + "-longpress")
    if not try_tap(["overflow", "more"], ["More", "⋮"], tag + "-overflow"):
        dump(tag + "-menu-probe")
    tap_any([], [action], tag + "-" + action.lower())
    time.sleep(2); dump(tag + "-after-" + action.lower())

def do_task(tag, second=False):
    tap_any([], ["Parity Files 4222"], tag + "-folder")
    time.sleep(2); dump(tag + "-in-folder")
    menu_action(tag + "-copy", "parity-notes", "Copy")
    # destination = same folder
    if not try_tap([], ["Parity Files 4222"], tag + "-dest-same"):
        dump(tag + "-dest-probe")
    dump(tag + "-before-save")  # before copy confirm (bug step)
    tap_any([], ["Copy", "Paste", "Copy here", "Select"], tag + "-copy-confirm")
    time.sleep(3); r = dump(tag + "-after-save")
    print("AFTER COPY UI (buggy: error, no copy)", texts(r), flush=True)
    if not find(r, substr="parity-notes (1)"):
        # buggy arm stops here by design; still attempt rename only if copy exists
        print("copy absent in UI - buggy shape, ending task", flush=True)
        return
    menu_action(tag + "-rename", "parity-notes (1)", "Rename")
    set_field(["name"], ["Name", "New name"], "parity-notes-copy", tag + "-new-name")
    dump(tag + "-before-save-rename")
    tap_any([], ["OK", "Rename", "Save"], tag + "-rename-ok")
    time.sleep(2); dump(tag + "-after-save-rename")
    menu_action(tag + "-move", "parity-notes-copy", "Move")
    tap_any([], ["Archive 4222"], tag + "-dest-archive")
    dump(tag + "-before-save-move")
    tap_any([], ["Move", "Paste", "Move here", "Select"], tag + "-move-confirm")
    time.sleep(3); dump(tag + "-after-save-move")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag); setup_server_login(tag, APP_URL)
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
