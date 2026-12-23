#!/usr/bin/env python3
"""nextcloud-talk-2280 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 15.
Bug: second same-named timetable.png overwrites first on server.
Right: 2 files, A preserved + renamed B. Check WebDAV Talk folder + hashes.
Gate: in-app attach route; if buggy renames/dialogs, share-intent route (bug.md)."""
import os, sys, time, hashlib, base64, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, ensure_user, dav, hrefs, ensure_trusted_and_app

PORT, PKG = 12407, "com.nextcloud.talk2"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
# 1x1 PNGs, distinct bytes (A red-ish / B blue-ish via trailing comment bytes)
PNG_A = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==") + b"PARITY-A"
PNG_B = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==") + b"PARITY-B-LONGER"
HASH_A, HASH_B = hashlib.sha256(PNG_A).hexdigest(), hashlib.sha256(PNG_B).hexdigest()
EVID = os.environ.get("EVIDENCE_DIR", "evidence")

def fixture(data, name="timetable.png"):
    os.makedirs(EVID, exist_ok=True)
    p = os.path.join(EVID, name)
    open(p, "wb").write(data)
    return p

def push_fixture(data):
    p = fixture(data)
    adb("push", p, "/sdcard/Pictures/timetable.png")
    adb("shell", "am", "broadcast", "-a",
        "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
        "-d", "file:///sdcard/Pictures/timetable.png")
    time.sleep(2)

def seed():
    ensure_trusted_and_app(PORT, "spreed")
    c = nc_client(PORT); enable_app(c, "spreed"); ensure_user(c, "bob")
    code, txt = dav(c, "PROPFIND", f"/remote.php/dav/files/{USER}/Talk/", depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:displayname/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if "timetable" in h:
            print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    print("hash A", HASH_A, "hash B", HASH_B, flush=True)
    return get()

def get():
    c = nc_client(PORT)
    code, txt = dav(c, "PROPFIND", f"/remote.php/dav/files/{USER}/Talk/", depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:displayname/></d:prop></d:propfind>")
    files = {}
    for h in hrefs(txt):
        name = urllib.parse.unquote(h.rstrip("/").split("/")[-1])
        if "timetable" in name:
            code2, raw = c.req("GET", h, raw=True)
            files[name] = hashlib.sha256(raw).hexdigest() if code2 == 200 else None
    print("talk files raw", files, flush=True)
    return {"file_count": len(files),
            "a_preserved": HASH_A in files.values(),
            "b_present": HASH_B in files.values()}

def attach(tag, msg, data):
    push_fixture(data)
    set_field(["message", "input"], ["Message", "Write a message"], msg, tag + "-msg")
    tap_any(["attach", "upload", "add"], ["Attach", "Upload", "Add file", "+"],
            tag + "-attach"); time.sleep(2); dump(tag + "-picker")
    tap_any([], ["timetable.png", "timetable"], tag + "-pick"); time.sleep(2)
    dump(tag + "-before-save")
    tap_any(["send", "upload", "confirm"], ["Send", "Upload", "Confirm", "OK"],
            tag + "-confirm"); time.sleep(6); dump(tag + "-after-save")

def do_task(tag, second=False):
    r = dump(tag+"-talk-home"); print("TALK HOME", texts(r), flush=True)
    if not try_tap(["fab", "add", "create", "new_conversation"], ["New conversation", "Create", "+"], tag + "-new"):
        # FAB icon bottom-right, no text/desc in dump (51301673906)
        adb("shell","input","tap","964","2220"); time.sleep(2)
    for i in range(6):
        r = dump(tag + "-new-form")
        print("NEW FORM", texts(r), flush=True)
        if len(texts(r)) > 2: break
        time.sleep(3)
    try_tap([], ["Group conversation", "Group"], tag + "-group"); time.sleep(1.5)
    set_field(["name", "title"], ["Name", "Conversation name"],
              "Timetable Parity2280", tag + "-name")
    set_field(["search", "participant"], ["Search", "Add participant"], "bob",
              tag + "-bob-search"); time.sleep(2); dump(tag + "-bob-results")
    try_tap([], ["bob"], tag + "-bob-pick"); time.sleep(1.5)
    dump(tag + "-before-save-conversation")
    tap_any(["create", "done", "next"], ["Create", "Done", "Next", "Open"],
            tag + "-create"); time.sleep(4); dump(tag + "-after-save-conversation")
    attach(tag + "-first", "Monday timetable", PNG_A)
    attach(tag + "-second", "Tuesday timetable", PNG_B)  # BUG STEP

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
