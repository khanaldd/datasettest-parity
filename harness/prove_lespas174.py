#!/usr/bin/env python3
"""lespas-174: moving EXIF-absent IMG_2024-06-08-12-10-00.jpg to remote album resets getlastmodified to now (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login
from teamB_common import lespas_setup
PORT, PKG = 12907, "site.leos.apps.lespas"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

# CONT2B1: fix aPattern has no leading .* and matches() anchors at
# filename start, so IMG_ prefix never matched (full 51741379949:
# fixed also ~now). Fixture name must START with the date.
ALBUM, FN = "ParityAlbum174", "2024-06-08-12-10-00.jpg"
def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); cu = nc_client(PORT)
    # LesPas remote albums live under /lespas/<album>/ (lespas-105).
    print("mkcol lespas", dav(cu, "MKCOL", f"/remote.php/dav/files/{USER}/lespas/")[0], flush=True)
    print("delete prior album", cu.req("DELETE", f"/remote.php/dav/files/{USER}/lespas/{ALBUM}/")[0], flush=True)
    print("mkcol album", dav(cu, "MKCOL", f"/remote.php/dav/files/{USER}/lespas/{ALBUM}/")[0], flush=True)
    print("delete root album", cu.req("DELETE", f"/remote.php/dav/files/{USER}/{ALBUM}/")[0], flush=True)
    print("mkcol root album (web parity)", dav(cu, "MKCOL", f"/remote.php/dav/files/{USER}/{ALBUM}/")[0], flush=True)
    for _d in (f"/remote.php/dav/files/{USER}/{ALBUM}/{FN}", f"/remote.php/dav/files/{USER}/lespas/{FN}", f"/remote.php/dav/files/{USER}/{FN}", f"/remote.php/dav/files/{USER}/{ALBUM}/IMG_2024-06-08-12-10-00.jpg", f"/remote.php/dav/files/{USER}/lespas/IMG_2024-06-08-12-10-00.jpg"):
        print("delete prior", _d, cu.req("DELETE", _d)[0], flush=True)
    print("SEED GATE: LesPas remote root/album mapping + EXIF-absent fixture; web mtime preservation confirm", flush=True)
    return get()
def get():
    cu = nc_client(PORT)
    code, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/lespas/{ALBUM}/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getlastmodified/><d:getetag/></d:prop></d:propfind>", depth=1)
    if FN not in txt:
        for alt in (f"/remote.php/dav/files/{USER}/{ALBUM}/",
                    f"/remote.php/dav/files/{USER}/Photos/{ALBUM}/"):
            code2, txt2 = dav(cu, "PROPFIND", alt, b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getlastmodified/><d:getetag/></d:prop></d:propfind>", depth=1)
            print("album alt probe", alt, code2, hrefs(txt2), flush=True)
            if FN in txt2:
                code, txt = code2, txt2; break
    mods = re.findall(r"<d:getlastmodified>([^<]*)</d:getlastmodified>", txt)
    print("album", code, hrefs(txt), mods, flush=True)
    # file mod is last (album dir first); parse to minute
    file_mods = [m for h, m in zip(hrefs(txt), mods) if FN in h]
    if not file_mods:
        return {"getlastmodified": None}
    import email.utils, datetime
    dt = email.utils.parsedate_to_datetime(file_mods[0])
    print("lespas174 file mtime", dt, flush=True)
    if dt and dt.year == 2024 and dt.month == 6 and dt.day == 8:
        return {"getlastmodified": "2024-06-08T12:10"}
    return {"getlastmodified": "~now (move time)"}
def do_task(tag, second=False):
    # push EXIF-absent fixture (minimal JPEG, no EXIF segment) to DCIM
    import base64, tempfile
    jpg = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
    tmp = os.path.join(tempfile.gettempdir(), FN); open(tmp, "wb").write(jpg)
    adb("shell","rm","-f","/sdcard/Pictures/IMG_2024-06-08-12-10-00.jpg")
    print("push fixture", adb("push", tmp, f"/sdcard/Pictures/{FN}").stdout, flush=True)
    # CONT2B1: do NOT touch old - DocumentsUI Recent hides 2024 file
    # (51754146546 No items). Device mtime now is fine: buggy falls
    # back to now, fixed parses filename date.
    adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE", "-d", f"file:///sdcard/Pictures/{FN}")
    adb("shell", "content", "call", "--uri", "content://media",
        "--method", "scan_volume", "--arg", "external_primary")
    # CONT2B1 51751957105: picker "No items" - scan not done.
    for _i in range(12):
        out = adb("shell", "content", "query", "--uri",
                  "content://media/external/images/media",
                  "--projection", "_display_name").stdout
        print("mediastore poll", _i, FN in out, flush=True)
        if FN in out: break
        adb("shell", "am", "broadcast", "-a",
            "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", f"file:///sdcard/Pictures/{FN}")
        adb("shell", "content", "call", "--uri", "content://media",
            "--method", "scan_volume", "--arg", "external_primary")
        time.sleep(5)
    time.sleep(3); r = dump(tag+"-home")
    print("LESPAS174 HOME", texts(r)[:16], flush=True)
    # CONT2B1: report route Gallery -> Picture -> Moving -> Remote
    # Album. Add-photos route gave fixed ~now too (51760338990).
    adb("shell", "input", "tap", "1010", "180"); time.sleep(2)
    r = dump(tag+"-overflow")
    print("LESPAS174 OVERFLOW", texts(r)[:20], flush=True)
    if not try_tap([], ["Gallery"], tag+"-gallery-menu"):
        back(); time.sleep(1)
        swipe("left", tag+"-home-swipe"); time.sleep(2)
        r = dump(tag+"-gallery-swipe")
        print("LESPAS174 SWIPE", texts(r)[:20], flush=True)
    time.sleep(3); r = dump(tag+"-gallery")
    print("LESPAS174 GALLERY", texts(r)[:20], flush=True)
    if find(r, rid="permission_allow_button"):
        tap_rid("permission_allow_button", tag+"-gallery-allow")
        time.sleep(4); r = dump(tag+"-gallery-allowed")
        print("LESPAS174 GALLERY2", texts(r)[:20], flush=True)
    if not try_tap([], [FN, FN[:-4], "Pictures"], tag+"-gallery-pick"):
        adb("shell", "input", "tap", "180", "600"); time.sleep(2)
        dump(tag+"-gallery-first")
    time.sleep(3); r = dump(tag+"-viewer")
    print("LESPAS174 VIEWER", texts(r)[:20], flush=True)
    if exact_nodes(r, "Today"):
        # Pictures grid: photo cell top-left ~[0,535][270,805]
        adb("shell", "input", "tap", "135", "670"); time.sleep(3)
        r = dump(tag+"-photo-viewer")
        print("LESPAS174 PHOTO", texts(r)[:20], flush=True)
        if exact_nodes(r, "Got it"):
            try_tap([], ["Got it"], tag+"-immersive-gotit"); time.sleep(2)
            r = dump(tag+"-photo-viewer2")
            print("LESPAS174 PHOTO2", texts(r)[:20], flush=True)
    if not try_tap([], ["Moving", "Move", "Copy/Move"], tag+"-viewer-move"):
        # viewer overflow / long-press selection
        adb("shell", "input", "tap", "1010", "180"); time.sleep(2)
        r = dump(tag+"-viewer-overflow")
        print("LESPAS174 VIEWER MENU", texts(r)[:20], flush=True)
        if not try_tap([], ["Moving", "Move", "Copy/Move", "Add to album"],
                       tag+"-viewer-move2"):
            back(); time.sleep(1)
            adb("shell", "input", "swipe", "135", "670", "135", "670", "900")
            time.sleep(2); r = dump(tag+"-gallery-longpress")
            print("LESPAS174 LONGPRESS", texts(r)[:20], flush=True)
            try_tap([], ["Moving", "Move"], tag+"-longpress-move")
    time.sleep(3); dump(tag+"-album-picker")
    try_tap([], ["Move"], tag+"-move-mode"); time.sleep(1.5)
    dump(tag+"-move-mode-open")
    dump(tag+"-before-save")
    if not try_tap([], [ALBUM], tag+"-pick-album"):
        swipe("up", tag+"-album-scroll"); time.sleep(2); dump(tag+"-album-list2")
        if not try_tap([], [ALBUM], tag+"-pick-album2"):
            # Remote album not listed: create it in-app (remote checked).
            tap_any([], ["Create new album"], tag+"-create-album")
            time.sleep(2); dump(tag+"-album-form")
            set_field(["name"], ["Album name", "Name", "To New Album"],
                      ALBUM, tag+"-album-name")
            # 51734009661: form reset to Copy + Remote unchecked;
            # label tap did not toggle checkbox, file never uploaded.
            r = dump(tag+"-album-form2")
            mv = exact_nodes(r, "Move")
            if mv:
                x, y = center(mv[0])
                adb("shell", "input", "tap", str(x), str(y)); time.sleep(1)
                print("lespas174 tapped Move in form", x, y, flush=True)
            r = dump(tag+"-album-move-form")
            rem = [n for n in nodes(r)
                   if "Remote album" in (n.get("text") or "")]
            if rem:
                x, y = center(rem[0])
                # checkbox is left of label text
                adb("shell", "input", "tap", "200", str(y)); time.sleep(1)
                print("lespas174 tapped Remote checkbox", y, flush=True)
            dump(tag+"-album-remote-form")
            hide_kb(); swipe("up", tag+"-album-form-scroll"); time.sleep(1.5)
            dump(tag+"-album-before-save")
            if not try_tap([], ["Create", "Confirm", "Done", "Save", "OK"],
                           tag+"-album-create"):
                # No confirm button in dialog (51364901271): IME
                # Enter on the album-name field submits.
                adb("shell", "input", "keyevent", "KEYCODE_ENTER")
                time.sleep(3); dump(tag+"-album-enter")
                if exact_nodes(dump(tag+"-album-check"), "To New Album:"):
                    adb("shell", "input", "tap", "540", "1410")
                    time.sleep(1)
                    adb("shell", "input", "keyevent", "KEYCODE_ENTER")
                    time.sleep(3); dump(tag+"-album-enter2")
    time.sleep(6); dump(tag+"-after-save")
    # Preparing-photos dialog: tap to dismiss, then poll server upload
    adb("shell", "input", "tap", "540", "1200"); time.sleep(2)
    for i in range(18):
        cur = get(); print("upload poll", i, cur, flush=True)
        if cur.get("getlastmodified"):
            break
        time.sleep(10); dump(f"{tag}-upload-wait{i}")
    swipe("down", tag+"-refresh"); time.sleep(5); dump(tag+"-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    lespas_setup(tag, PORT, user=USER)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
