#!/usr/bin/env python3
"""lespas-105 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 12.
Bug: PickVisualMedia hides names -> server files renamed incrementing numbers.
Right: 20230128_120001..120005.jpg preserved. Check WebDAV album folder.
Gate: emulator Android picker may expose names to buggy app (bug.md)."""
import os, sys, time, base64, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, dav, hrefs
from teamB_common import lespas_setup

PORT, PKG = 12405, "site.leos.apps.lespas"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
NAMES = [f"20230128_12000{i}.jpg" for i in range(1, 6)]
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
    "2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
EVID = os.environ.get("EVIDENCE_DIR", "evidence")

def fixtures():
    os.makedirs(EVID, exist_ok=True)
    paths = []
    for n in NAMES:
        p = os.path.join(EVID, n)
        open(p, "wb").write(JPEG + n.encode())
        paths.append(p)
    return paths

def push_fixtures():
    for p in fixtures():
        adb("push", p, "/sdcard/Pictures/" + os.path.basename(p))
    # 51454109353: Recent "No items" in fresh explore-fixed; scan
    # each file individually and verify MediaStore indexing.
    for p in fixtures():
        adb("shell", "am", "broadcast", "-a",
            "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", "file:///sdcard/Pictures/" + os.path.basename(p))
    adb("shell", "cmd", "media_session", "list-sessions")
    time.sleep(5)
    q = adb("shell", "content", "query", "--uri",
            "content://media/external/images/media",
            "--projection", "_display_name")
    print("mediastore query", q.stdout[:500], q.stderr[:200], flush=True)

def seed():
    c = nc_client(PORT)
    code, txt = dav(c, "PROPFIND", f"/remote.php/dav/files/{USER}/", depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:displayname/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if "Parity" in urllib.parse.unquote(h) and "LesPas" in urllib.parse.unquote(h):
            print("delete prior album", h, c.req("DELETE", h)[0], flush=True)
    # 51435930227: album under /lespas/ was NOT deleted, so buggy-2/3
    # before-state already wrong (contamination). Delete explicitly.
    alb = f"/remote.php/dav/files/{USER}/lespas/Parity%20LesPas%20105/"
    print("delete lespas album", alb, c.req("DELETE", alb)[0], flush=True)
    time.sleep(2)
    return get()

def get():
    c = nc_client(PORT)
    code, txt = dav(c, "PROPFIND", f"/remote.php/dav/files/{USER}/", depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:displayname/></d:prop></d:propfind>")
    albums = [h for h in hrefs(txt)
              if "LesPas" in urllib.parse.unquote(h) or "Parity" in urllib.parse.unquote(h)]
    # Album lives under /lespas/ (51387144835 DAV PUTs there).
    albums.append(f"/remote.php/dav/files/{USER}/lespas/Parity%20LesPas%20105/")
    print("album candidates", albums, flush=True)
    files = []
    for alb in albums:
        if not alb.endswith("/"):
            continue
        code, txt2 = dav(c, "PROPFIND", alb, depth=1,
                         body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                              b"<d:prop><d:displayname/></d:prop></d:propfind>")
        for h in hrefs(txt2):
            name = urllib.parse.unquote(h.rstrip("/").split("/")[-1])
            if name.lower().endswith((".jpg", ".jpeg", ".png")):
                files.append(name)
    files = sorted(files)
    print("lespas105 files", files, flush=True)
    if files == NAMES:
        return {"filenames": NAMES}
    if len(files) >= 5 and all(f[0].isdigit() for f in files):
        return {"filenames": "incrementing numeric names"}
    return {"filenames": files}

def do_task(tag, second=False):
    push_fixtures()
    tap_any(["fab", "add"], ["Add photos", "Add", "+"], tag + "-add")
    time.sleep(3); dump(tag + "-picker")
    order = list(reversed(NAMES)) if second else NAMES
    picked = 0
    names_visible = []
    for _try in range(4):
        r = dump(tag + f"-picker-check{_try}")
        names_visible = [n for n in order if exact_nodes(r, n)]
        if names_visible:
            break
        time.sleep(3)
    print("picker names visible list", names_visible, flush=True)
    if not names_visible and exact_nodes(r, "Recent files"):
        # DocumentsUI Recent empty (MediaStore indexed 1/5): browse
        # Pictures folder via hamburger menu instead.
        adb("shell", "input", "tap", "73", "190"); time.sleep(2)
        r = dump(tag + "-picker-menu"); print("PICKER MENU", texts(r), flush=True)
        if try_tap([], ["Pictures", "Downloads", "Images"], tag + "-picker-folder"):
            time.sleep(3)
            for _try in range(3):
                r = dump(tag + f"-picker-folder-check{_try}")
                names_visible = [n for n in order if exact_nodes(r, n)]
                print("folder names visible", names_visible, texts(r), flush=True)
                if names_visible:
                    break
                time.sleep(2)
    if names_visible:
        # 51435930227 fixed GetContent: single tap returns immediately
        # with 1 file. Long-press first to enter multi-select, then
        # tap the rest (select actions still 5 total).
        first_name = names_visible[0]
        first = exact_nodes(r, first_name)
        if first:
            x, y = center(first[0])
            adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
            time.sleep(2); picked += 1
            r = dump(tag + "-picker-multiselect")
            print("MULTISELECT", texts(r), flush=True)
        for n in order:
            if n == first_name:
                continue
            if try_tap([], [n, n[:-4]], tag + "-pick-" + n[-5]):
                picked += 1
            else:
                adb("shell", "input", "swipe", "540", "1800", "540", "900", "300")
                time.sleep(2); dump(tag + "-picker-scroll")
                if try_tap([], [n, n[:-4]], tag + "-pick2-" + n[-5]):
                    picked += 1
            time.sleep(1)
    else:
        for n in order:
            if try_tap([], [n, n[:-4]], tag + "-pick-" + n[-5]):
                picked += 1
            time.sleep(1)
    if picked < 5:  # picker shows thumbnails only: tap grid cells (explore-lock)
        print(f"picker names visible {picked}/5, tapping grid cells", flush=True)
        # Picker grid cells (51387144835): rows y~820/1180.
        for i, (x, y) in enumerate([(180, 820), (540, 820), (900, 820),
                                    (180, 1180), (540, 1180)]):
            adb("shell", "input", "tap", str(x), str(y)); time.sleep(1)
            dump(f"{tag}-grid{i}")
    dump(tag + "-before-save-picker")
    # Picker confirm may be Open/Select (DocumentsUI) or Add (photo
    # picker); if Copy sheet already showing, picker already returned.
    r = dump(tag + "-picker-done-check")
    if not exact_nodes(r, "Create new album"):
        tap_any(["done", "add", "next", "open", "select"],
                ["Add", "Done", "Next", "Select", "Open"],
                tag + "-picker-done")
    time.sleep(3); dump(tag + "-after-save-picker")
    tap_any([], ["Create new album", "New album", "To New Album"], tag + "-new-album")
    time.sleep(2); dump(tag + "-album-form")
    set_field(["name", "title"], ["Album name", "Name", "To New Album"],
              "Parity LesPas 105", tag + "-album-name")
    try_tap([], ["Remote album"], tag + "-remote-check"); time.sleep(1.5)
    dump(tag + "-before-save")
    # Copy dialog has no confirm button (51383071104, cf lespas-174):
    # submit with IME Enter on the album-name field.
    try_tap([], ["Parity LesPas 105"], tag + "-album-name-focus")
    time.sleep(1)
    adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(4)
    dump(tag + "-album-enter")
    if exact_nodes(dump(tag + "-album-enter-check"), "To New Album:"):
        adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(4)
    if not try_tap([], ["Create", "Confirm", "Done", "Save", "OK"],
                   tag + "-create"):
        # Sheet buttons below fold: drag sheet up, then bottom-right.
        adb("shell", "input", "swipe", "540", "1600", "540", "600", "400")
        time.sleep(2); dump(tag + "-album-sheet-up")
        if not try_tap([], ["Create", "Confirm", "Done", "Save", "OK"],
                       tag + "-create2"):
            adb("shell", "input", "tap", "900", "2250"); time.sleep(2)
            dump(tag + "-create-coord")
    time.sleep(8); dump(tag + "-after-save")
    for i in range(6):  # wait upload completion, poll server end-state
        state = get(); print("upload poll", i, state, flush=True)
        if state["filenames"] == NAMES or state["filenames"] == "incrementing numeric names" or (isinstance(state["filenames"], list) and len(state["filenames"]) >= 5):
            break
        time.sleep(10); dump(f"{tag}-upload-wait{i}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    push_fixtures()  # early: MediaStore indexing during setup
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    lespas_setup(tag, PORT); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
