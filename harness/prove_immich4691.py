#!/usr/bin/env python3
"""immich-4691 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 12-20.
Bug: first typed char of new asset description dropped.
Right: Alpha/Bravo/Charlie full. Seed 3 photos, empty descriptions,
delete Harbour album each arm; album built in-app. Type ONCE, never
self-correct (visible-fault caveat: record if field shows dropped char)."""
import os, sys, time, base64, uuid, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from immich_common import setup_immich

PORT, PKG = 12500, "app.alextran.immich"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
EMAIL = "parity@example.invalid"
DESCS = ["Alpha harbour at dawn", "Bravo pier at noon", "Charlie boats at dusk"]
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
    "2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
_client, _assets = None, []

def client():
    global _client
    if _client:
        return _client
    c = Client(BASE); wait_health(c, "/api/server/ping", want=(200, 404))
    code, out = 0, {}
    for _try in range(24):  # signup retry: proxy 500s until server ready
        c.json("POST", "/api/auth/admin-sign-up", {"email": EMAIL, "password": PASS, "name": "Parity", "firstName": "Parity", "lastName": "User"})
        code, out = c.json("POST", "/api/auth/login", {"email": EMAIL, "password": PASS})
        if isinstance(out, dict) and out.get("accessToken"): break
        print("immich auth retry", _try, code, flush=True); time.sleep(5)
    token = out.get("accessToken") if isinstance(out, dict) else None
    if not token:
        raise RuntimeError(f"immich login gate {code} {str(out)[:300]}")
    c.headers["Authorization"] = f"Bearer {token}"  # memory only
    _client = c
    return c

def seed():
    global _assets
    c = client()
    if not _assets:
        for i in range(1, 4):
            boundary = uuid.uuid4().hex; parts = []
            for name, val in [("deviceAssetId", f"parity4691-{i}"),
                              ("deviceId", "parity-device"),
                              ("isFavorite", "false"),
                              ("fileCreatedAt", f"2026-03-1{i}T10:00:00.000Z"),
                              ("fileModifiedAt", f"2026-03-1{i}T10:00:00.000Z")]:
                parts.append((f"--{boundary}\r\nContent-Disposition: form-data; "
                              f'name="{name}"\r\n\r\n{val}\r\n').encode())
            parts.append((f"--{boundary}\r\nContent-Disposition: form-data; "
                          f'name="assetData"; filename="parity4691-{i}.jpg"\r\n'
                          "Content-Type: image/jpeg\r\n\r\n").encode() + JPEG + bytes([i]) * 64 +
                         f"\r\n--{boundary}--\r\n".encode())
            code, txt = c.req("POST", "/api/asset/upload", b"".join(parts),
                              {"Content-Type": f"multipart/form-data; boundary={boundary}"})
            try:
                _assets.append(json.loads(txt).get("id"))
            except Exception:
                pass
            print("upload", i, code, _assets[-1], flush=True)
    if len([a for a in _assets if a]) != 3:
        raise RuntimeError(f"seed gate: assets {_assets}")
    # reset: empty descriptions (bug only on NEW description), delete album
    for a in _assets:
        c.json("PUT", f"/api/asset/{a}", {"description": ""})
    code, albums = c.json("GET", "/api/album")
    if code != 200:
        code, albums = c.json("GET", "/api/albums")
    for alb in albums if isinstance(albums, list) else []:
        if alb.get("albumName") == "Harbour Parity4691":
            print("delete album", alb.get("id"),
                  c.req("DELETE", f"/api/album/{alb['id']}")[0], flush=True)
    return get()

def get():
    c = client(); out = []
    for a in _assets:
        code, asset = c.json("GET", f"/api/asset/assetById/{a}")
        ex = asset.get("exifInfo", {}) if isinstance(asset, dict) else {}
        out.append({"id": a, "description": ex.get("description")})
    print("raw assets", out, flush=True)
    return {"descriptions": [o["description"] for o in out]}

def describe(tag, idx, text):
    tap_any(["info", "details"], ["Info", "Details"], f"{tag}-info{idx}")
    time.sleep(2); dump(f"{tag}-info{idx}-open")
    tap_any(["description"], ["Description", "Add a description"],
            f"{tag}-desc{idx}-field")
    time.sleep(1.5); dump(f"{tag}-desc{idx}-empty")
    type_text(text, f"{tag}-desc{idx}")  # once only; no correction
    dump(f"{tag}-desc{idx}-before-save")
    if not try_tap([], ["Done", "Save", "Close", "OK"], f"{tag}-desc{idx}-close"):
        back()
    time.sleep(3); dump(f"{tag}-desc{idx}-after-save")

def do_task(tag, second=False):
    order = [2, 1, 0] if second else [0, 1, 2]
    tap_any([], ["Albums"], tag + "-albums"); time.sleep(3)
    dump(tag + "-albums-open")
    tap_any(["create", "add"], ["Create album", "New album", "Create"],
            tag + "-create"); time.sleep(2); dump(tag + "-create-form")
    set_field(["name", "title"], ["Album name", "Name", "Title"],
              "Harbour Parity4691", tag + "-album-name")
    dump(tag + "-before-save-album")
    tap_any(["create", "done", "save"], ["Create", "Done", "Save"],
            tag + "-album-confirm"); time.sleep(3)
    dump(tag + "-after-save-album")
    if try_tap([], ["Add photos", "Add assets", "Add"], tag + "-add-photos"):
        time.sleep(3); dump(tag + "-picker")
        for i in range(3):  # select 3 thumbnails (explore-lock grid coords)
            adb("shell", "input", "tap", str(180 + i * 360), "600")
            time.sleep(1); dump(f"{tag}-select{i}")
        dump(tag + "-before-save-add")
        tap_any(["done", "add", "confirm"], ["Done", "Add", "Confirm"],
                tag + "-add-confirm"); time.sleep(4)
        dump(tag + "-after-save-add")
    tap_any([], ["Harbour Parity4691"], tag + "-album"); time.sleep(3)
    dump(tag + "-album-open")
    for n, idx in enumerate(order):
        if n == 0:
            if not try_tap([], [f"parity4691-{idx+1}", "Photo"], tag + "-photo0"):
                adb("shell", "input", "tap", "270", "600"); time.sleep(2)
        else:
            swipe("left" if not second else "right", f"{tag}-next{n}")
        dump(f"{tag}-photo{idx}-open")
        describe(tag, idx, DESCS[idx])
        back(); time.sleep(1.5)
    dump(tag + "-before-save"); dump(tag + "-after-save")

def setup_4691(tag):
    """51435916845: v1.83 server field typed OK but set_field check
    read '' (Flutter semantics), retries then typed URL into Email
    on the auto-advanced Login screen. Tolerant flow: tap server
    EditText, type URL once (no clear on fresh field), accept either
    Next button or already-on-Login, then creds by Login-relative
    coords with email cleared first."""
    r = dump(tag + "-setup0"); print("SETUP4691", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if edits:
        tap_node(edits[0]); time.sleep(1)
    else:
        adb("shell", "input", "tap", "540", "1016"); time.sleep(1)
    type_value(APP_URL); time.sleep(3)
    r = dump(tag + "-server-typed"); print("SERVER TYPED", texts(r), flush=True)
    if not exact_nodes(r, "Login"):
        hide_kb(); time.sleep(1)
        r = dump(tag + "-server-filled"); print("SERVER FILLED", texts(r), flush=True)
        if exact_nodes(r, "Next"):
            x, y = center(exact_nodes(r, "Next")[0])
            adb("shell", "input", "tap", str(x), str(y))
        time.sleep(5)
        r = dump(tag + "-creds"); print("CREDS", texts(r), flush=True)
    login = exact_nodes(r, "Login")
    if not login:
        raise RuntimeError(f"4691 creds gate: no Login ui={texts(r)}")
    ly = center(login[0])[1]
    print("login centre y", ly, flush=True)
    # Email ~347px above Login (immich_common), Password ~175 above.
    adb("shell", "input", "tap", "540", str(ly - 347)); time.sleep(1.5)
    clear_field(); type_value(EMAIL); time.sleep(1)
    dump(tag + "-email-typed")
    adb("shell", "input", "keyevent", "KEYCODE_TAB"); time.sleep(1)
    dump(tag + "-pass-focus")
    type_value(PASS); time.sleep(1)
    hide_kb(); time.sleep(1)
    r = dump(tag + "-creds-filled"); print("CREDS FILLED", texts(r), flush=True)
    tap_any([], ["Login"], tag + "-login")
    for i in range(16):
        time.sleep(4)
        r = dump(f"{tag}-after-login{i}"); r = dismiss_dialogs(r, tag)
        print("AFTER LOGIN", i, texts(r), flush=True)
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if "Invalid Email" in t or "Incorrect" in t:
            raise RuntimeError(f"4691 login rejected ui={texts(r)}")
        if exact_nodes(r, "Login") and i in (5, 10):
            tap_any([], ["Login"], tag + "-login-retry"); continue
        if not exact_nodes(r, "Login"):
            return r
    raise RuntimeError(f"4691 login gate: still on login ui={texts(r)}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
                 "READ_EXTERNAL_STORAGE", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}"); launch(pkg, tag)
    setup_4691(tag); time.sleep(6)
    dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
