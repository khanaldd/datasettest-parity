#!/usr/bin/env python3
"""nextcloud-talk-2280 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 15.
Bug: second same-named timetable.png overwrites first on server.
Right: 2 files, A preserved + renamed B. Check WebDAV Talk folder + hashes.
Gate: in-app attach route; if buggy renames/dialogs, share-intent route (bug.md)."""
import os, sys, time, hashlib, base64, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app, ensure_user, dav, hrefs, ensure_trusted_and_app, companion_login

PORT, PKG = 12407, "com.nextcloud.talk2"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
# 1x1 PNGs, distinct bytes (A red-ish / B blue-ish via trailing comment bytes)
def _png(rgb):
    # Valid 16x16 PNG, distinct pixels (51489113547: trailing-bytes PNG
    # may fail Talk bitmap decode -> upload silently dropped)
    import struct, zlib
    raw = b"".join(b"\x00" + bytes(rgb) * 16 for _ in range(16))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
PNG_A, PNG_B = _png((255, 0, 0)), _png((0, 0, 255))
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
    # Pin spreed 14.0.3 exactly (seed.md G1): appstore latest 14.0.11
    # leaves Talk 14.1.0 on import spinner (51471983734).
    import subprocess as _sp
    _ps = _sp.run(["docker", "ps", "--filter", f"publish={PORT}",
                   "--format", "{{.Names}}"], capture_output=True, text=True)
    _name = _ps.stdout.split()[0]
    _cmd = ("cd /tmp && curl -sL -o spreed.tar.gz "
            "https://github.com/nextcloud-releases/spreed/releases/download/"
            "v14.0.3/spreed-v14.0.3.tar.gz && mkdir -p /var/www/html/custom_apps "
            "&& tar -xzf spreed.tar.gz -C /var/www/html/custom_apps && "
            "ls /var/www/html/custom_apps/spreed/appinfo/info.xml")
    _r = _sp.run(["docker", "exec", "-u", "www-data", _name, "sh", "-c", _cmd],
                 capture_output=True, text=True, timeout=300)
    print("spreed pin", _r.returncode, _r.stdout[-300:], _r.stderr[-300:], flush=True)
    ensure_trusted_and_app(PORT, None)
    from nc_common import occ as _occ
    _occ(PORT, "app:enable", "spreed")
    _occ(PORT, "app:list")
    # Import spinner forever (51453323930): docker overwrite.cli.url
    # defaults to localhost, login-flow handover may point app there.
    from nc_common import occ
    occ(PORT, "config:system:set", "overwrite.cli.url",
        f"--value=http://10.0.2.2:{PORT}")
    occ(PORT, "config:system:get", "overwrite.cli.url")
    c = nc_client(PORT); enable_app(c, "spreed"); ensure_user(c, "bob")
    # Talk upload share 404s if Talk/ folder absent (51503238590 logcat:
    # UploadAndShareFilesWorker SUCCESS, ShareOperationWorker HTTP 404).
    # Website creates it; app does not. Pre-create as seed fixture.
    print("mkcol Talk", dav(c, "MKCOL", f"/remote.php/dav/files/{USER}/Talk/")[0], flush=True)
    code, txt = dav(c, "PROPFIND", f"/remote.php/dav/files/{USER}/Talk/", depth=1,
                    body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                         b"<d:prop><d:displayname/></d:prop></d:propfind>")
    for h in hrefs(txt):
        if "timetable" in h:
            print("delete prior", h, c.req("DELETE", h)[0], flush=True)
    print("hash A", HASH_A, "hash B", HASH_B, flush=True)
    code, room = c.json("POST", "/ocs/v2.php/apps/spreed/api/v4/room",
                        {"roomType": 2, "roomName": "Timetable Parity2280"}, form=True)
    print("seed room", code, str(room)[:500], flush=True)
    return get()

def get():
    c = nc_client(PORT)
    # Walk root + subfolders (51489113547: app upload not in Talk/ depth1;
    # website landed there. Find wherever app puts it.)
    all_hrefs = []
    for base in [f"/remote.php/dav/files/{USER}/",
                 f"/remote.php/dav/files/{USER}/Talk/"]:
        code, txt = dav(c, "PROPFIND", base, depth=1,
                        body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                             b"<d:prop><d:displayname/></d:prop></d:propfind>")
        hs = hrefs(txt); print("hrefs", base, hs, flush=True)
        all_hrefs += hs
        for h in hs:
            if h.endswith("/") and "timetable" not in h.lower():
                code2, txt2 = dav(c, "PROPFIND", h, depth=1,
                                  body=b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                                       b"<d:prop><d:displayname/></d:prop></d:propfind>")
                hs2 = hrefs(txt2)
                if any("timetable" in x.lower() for x in hs2):
                    print("hrefs sub", h, hs2, flush=True)
                all_hrefs += hs2
    files = {}
    for h in all_hrefs:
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
    # set_field splice-check fails on Talk message box (51476739541)
    if not try_tap(["message_input", "chat_input"], ["Enter a message"], tag + "-msg-tap"):
        adb("shell", "input", "tap", "500", "2250"); time.sleep(1)
    type_value(msg); time.sleep(1); dump(tag + "-msg-typed")
    # Send the text message first (51486464280: never sent, texts merged)
    try_tap(["send"], ["Send message", "Send"], tag + "-send-msg")
    time.sleep(3); dump(tag + "-msg-sent")
    tap_any(["attach", "upload", "add"], ["Attach", "Upload", "Add file", "+"],
            tag + "-attach"); time.sleep(2); dump(tag + "-picker")
    # Add-to-conversation sheet (51479284215)
    try_tap([], ["Upload from device"], tag + "-upload-device"); time.sleep(3)
    dump(tag + "-file-picker")
    tap_any([], ["timetable.png", "timetable"], tag + "-pick"); time.sleep(2)
    dump(tag + "-before-save")
    tap_any(["send", "upload", "confirm"], ["YES", "Send", "Upload", "Confirm", "OK"],
            tag + "-confirm"); time.sleep(3); dump(tag + "-confirm-done")
    # Media permission dialog blocks upload (51486464280); pm grant did
    # not pre-empt it for this old targetSdk. Tap Allow, never Don't allow.
    for _ in range(3):
        r = dump(tag + "-perm-probe")
        if exact_nodes(r, "Allow"):
            try_tap([], ["Allow"], tag + "-allow-perm"); time.sleep(4)
            dump(tag + "-perm-allowed")
            # upload may resume or need a fresh confirm/send tap
            try_tap(["send", "upload", "confirm"],
                    ["YES", "Send", "Upload", "Confirm", "OK"], tag + "-confirm2")
            time.sleep(4)
        else:
            break
    time.sleep(20); dump(tag + "-after-save")

def do_task(tag, second=False):
    # 51449214127: post-Grant account-import spinner ("Talk" + ProgressBar)
    # forever; capabilities/user fetched, no room request. Escalate:
    # long wait -> back -> relaunch + dismiss dialogs -> wait again.
    for i in range(55):  # ~6min: import may hang on push-proxy timeout
        r = dump(tag+"-talk-home"); print("TALK HOME", i, texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
        if exact_nodes(r, "Timetable Parity2280"):
            tap_any([], ["Timetable Parity2280"], tag+"-open-room"); time.sleep(5)
            dump(tag+"-room"); break
        t = " ".join((x[0] or "") for x in texts(r))
        if "Connect to your account" in t or "Server address" in t:
            raise RuntimeError(f"talk login not persisted ui={texts(r)}")
        if len(texts(r)) > 3 and "Talk" in t:
            break
        time.sleep(4)
    else:
        raise RuntimeError(f"talk home never loaded ui={texts(r)}")
    if not exact_nodes(dump(tag+"-room-probe"), "Timetable Parity2280"):
        # fall back to create flow
        if not try_tap(["fab", "add", "create", "new_conversation"], ["New conversation", "Create", "+"], tag + "-new"):
            adb("shell","input","tap","964","2220"); time.sleep(2)
        for i in range(10):
            r = dump(tag + "-new-form"); print("NEW FORM", texts(r), flush=True)
            if len(texts(r)) > 2: break
            time.sleep(3)
        try_tap([], ["Group conversation", "Group", "Create a new conversation"], tag + "-group"); time.sleep(1.5)
        set_field(["name", "title"], ["Name", "Conversation name"],
                  "Timetable Parity2280", tag + "-name")
        tap_any(["create", "done", "next"], ["Create", "Done", "Next", "Open"],
                tag + "-create"); time.sleep(4); dump(tag + "-after-save-conversation")
    attach(tag + "-first", "Monday timetable", PNG_A)
    attach(tag + "-second", "Tuesday timetable", PNG_B)  # BUG STEP

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    # Companion Files import route: direct login-flow handover spins
    # forever (51474325218, spreed 14.0.3 pinned). Sign in via Files
    # first, then Talk imports the account.
    companion_login(tag, PORT)
    pkg = install_discover(apk, tag, PKG)
    for _pkg in [PKG, "com.nextcloud.client"]:
        for _p in ["android.permission.READ_EXTERNAL_STORAGE",
                   "android.permission.WRITE_EXTERNAL_STORAGE",
                   "android.permission.READ_MEDIA_IMAGES",
                   "android.permission.READ_MEDIA_VIDEO",
                   "android.permission.READ_MEDIA_AUDIO"]:
            adb("shell", "pm", "grant", _pkg, _p)
    launch(pkg, tag); time.sleep(5)
    r = dump(tag + "-import-probe"); print("IMPORT PROBE", texts(r), flush=True)
    if not try_tap([], ["Import account", "parity", "Use account"], tag + "-import"):
        setup_server_login(tag, APP_URL)
    time.sleep(5); dump(tag + "-ready")
    # 51437694264: force-stop+relaunch triggered "Unsupported server" dialog
    # (ready screen was Talk list before); do not relaunch, just settle.
    time.sleep(10); dump(tag+"-settled")
    try:
        do_task(tag, second=second)
    except Exception:
        out = adb("shell", "logcat", "-d", "-t", "400").stdout
        print("LOGCAT TAIL", out[-6000:], flush=True)
        raise
    time.sleep(5)
    _lc = adb("shell", "logcat", "-d", "-t", "800").stdout or ""
    for _l in _lc.splitlines():
        if any(k in _l.lower() for k in ("upload", "talk", "nextcloud", "exception", "error")):
            print("LOGCAT", _l[:300], flush=True)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
