#!/usr/bin/env python3
"""immich-8670: typed lat/long lost on Update without keyboard Done; right 45.4642/9.1900 (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from immich_common import setup_immich
PORT, PKG = 12902, "app.alextran.immich"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

EMAIL = "parity@example.invalid"
_client, _asset = None, None
def client():
    global _client
    if _client: return _client
    c = Client(BASE); wait_health(c, "/api/server/ping", want=(200, 404))
    code, out = 0, {}
    for _try in range(24):  # signup retry: proxy 500s until server ready
        c.json("POST", "/api/auth/admin-sign-up", {"email": EMAIL, "password": PASS, "name": "Parity", "firstName": "Parity", "lastName": "User"})
        code, out = c.json("POST", "/api/auth/login", {"email": EMAIL, "password": PASS})
        if isinstance(out, dict) and out.get("accessToken"): break
        print("immich auth retry", _try, code, flush=True); time.sleep(5)
    tok = out.get("accessToken") if isinstance(out, dict) else None
    if not tok: raise RuntimeError(f"immich login gate {code} {str(out)[:300]}")
    c.headers["Authorization"] = "Bearer " + tok  # memory only
    _client = c; return c
def seed():
    # 51744407368: PUT reset location -> 400, fixed-2 before stayed right.
    # Fresh asset per arm: delete prior, upload unique.
    global _asset
    c = client()
    if _asset:
        print("delete prior asset", c.json("DELETE", "/api/assets", {"ids": [_asset], "force": True})[0], flush=True)
        _asset = None
    import base64, uuid, datetime
    jpg = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
    # 51748946035: identical jpg -> duplicate asset. Unique trailing bytes.
    jpg = jpg + uuid.uuid4().bytes
    b = uuid.uuid4().hex; parts = []
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    for name, val in [("deviceAssetId","parity8670-"+uuid.uuid4().hex[:8]),("deviceId","parity-device"),("fileCreatedAt",ts),("fileModifiedAt",ts)]:
        parts.append((f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n").encode())
    parts.append((f"--{b}\r\nContent-Disposition: form-data; name=\"assetData\"; filename=\"parity-location.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n").encode()+jpg+f"\r\n--{b}--\r\n".encode())
    code, txt = c.req("POST", "/api/assets", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"})
    try: _asset = json.loads(txt).get("id")
    except Exception: pass
    print("upload", code, _asset, flush=True)
    if not _asset: raise RuntimeError("seed gate: asset upload failed")
    return get()
def get():
    c = client(); code, a = c.json("GET", f"/api/assets/{_asset}")
    ex = a.get("exifInfo", {}) if isinstance(a, dict) else {}
    out = {"latitude": ex.get("latitude"), "longitude": ex.get("longitude")}
    print("immich location", out, flush=True); return out
def do_task(tag, second=False):
    # 51305918326: asset thumbnail top-left ~(132,750); Photos tab
    # tap was a no-op. Tap thumbnail coordinate.
    adb("shell", "input", "tap", "132", "750"); time.sleep(3)
    r = dump(tag+"-photo-open"); print("PHOTO OPEN", texts(r), flush=True)
    if not try_tap(["info", "details"], ["Info", "Details"], tag + "-info"):
        swipe("up", tag + "-info-swipe"); time.sleep(2)
        r = dump(tag + "-info-panel"); print("INFO PANEL", texts(r), flush=True)
    time.sleep(2); dump(tag+"-info-open")
    adb("shell", "input", "tap", "540", "1200"); time.sleep(2); dump(tag+"-loc-row"); adb("shell", "input", "tap", "540", "1304"); time.sleep(2); dump(tag+"-edit-loc"); time.sleep(2); dump(tag+"-loc-form")
    fields = [("Latitude", "45.4642"), ("Longitude", "9.1900")]
    if second: fields = fields[::-1]  # alt order, same no-Done rule
    ys = {"Latitude": 795, "Longitude": 1005}
    for lab, val in fields:
        adb("shell", "input", "tap", "540", str(ys[lab])); time.sleep(1)
        clear_field(); type_value(val); time.sleep(0.5)
        dump(tag+"-"+lab.lower()+"-typed")
    # BUG STEP: tap Update WITHOUT keyboard Done
    dump(tag+"-before-save")
    tap_any(["update","save","done"], ["Update", "Save", "Done", "Confirm"], tag+"-update"); time.sleep(5); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
                 "READ_EXTERNAL_STORAGE", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    launch(pkg, tag)
    setup_immich(tag, APP_URL, EMAIL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
