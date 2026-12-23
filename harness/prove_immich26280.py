#!/usr/bin/env python3
"""immich-26280 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 12.
Bug: timezone edit stores UTC/shifted. Right: +06:00, 2026-03-14 19:49.
Seed: admin sign-up/login, upload timezone-less JPEG, album Harbour Trip;
reset asset date each arm. Check GET /api/assets/{id} exifInfo.
Gate: fixture JPEG must be timezone-less; generated 1x1 has no EXIF offset."""
import os, sys, time, base64, uuid
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from immich_common import setup_immich

PORT, PKG = 12404, "app.alextran.immich"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
EMAIL = "parity@example.invalid"
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////"
    "2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
_client, _asset, _album = None, None, None

def client():
    global _client
    if _client:
        return _client
    c = Client(BASE); wait_health(c, "/api/server/ping", want=(200,))
    code, out = 0, {}
    for _try in range(24):  # signup retry: proxy 500s until server ready
        c.json("POST", "/api/auth/admin-sign-up", {"email": EMAIL, "password": PASS, "name": "Parity", "firstName": "Parity", "lastName": "User"})
        code, out = c.json("POST", "/api/auth/login", {"email": EMAIL, "password": PASS})
        if isinstance(out, dict) and out.get("accessToken"): break
        print("immich auth retry", _try, code, flush=True); time.sleep(5)
    token = out.get("accessToken") if isinstance(out, dict) else None
    if not token:
        raise RuntimeError(f"immich login gate {code} {str(out)[:300]}")
    c.headers["Authorization"] = f"Bearer {token}"  # memory only, never printed
    _client = c
    return c

def seed():
    global _asset, _album
    c = client()
    if not _asset:
        boundary = uuid.uuid4().hex
        parts = []
        for name, val in [("deviceAssetId", "parity26280-1"),
                          ("deviceId", "parity-device"),
                          ("fileCreatedAt", "2026-03-14T19:49:00.000Z"),
                          ("fileModifiedAt", "2026-03-14T19:49:00.000Z")]:
            parts.append((f"--{boundary}\r\nContent-Disposition: form-data; "
                          f'name="{name}"\r\n\r\n{val}\r\n').encode())
        parts.append((f"--{boundary}\r\nContent-Disposition: form-data; "
                      'name="assetData"; filename="harbour-dusk.jpg"\r\n'
                      "Content-Type: image/jpeg\r\n\r\n").encode() + JPEG +
                     f"\r\n--{boundary}--\r\n".encode())
        code, txt = c.req("POST", "/api/assets", b"".join(parts),
                          {"Content-Type": f"multipart/form-data; boundary={boundary}"})
        import json as _j
        try:
            _asset = _j.loads(txt).get("id")
        except Exception:
            pass
        print("upload asset", code, _asset, flush=True)
        code, alb = c.json("POST", "/api/albums",
                           {"albumName": "Harbour Trip", "assetIds": [_asset]})
        _album = alb.get("id") if isinstance(alb, dict) else None
        print("album", code, _album, flush=True)
    if not _asset:
        raise RuntimeError("seed gate: asset upload failed")
    # reset to timezone-less-ish baseline each arm (record exact before-state)
    c.json("PUT", f"/api/assets/{_asset}",
           {"dateTimeOriginal": "2026-03-14T19:49:00.000Z"})
    return get()

def get():
    if not _asset:
        return {"exifInfo": None}
    c = client()
    code, a = c.json("GET", f"/api/assets/{_asset}")
    ex = a.get("exifInfo", {}) if isinstance(a, dict) else {}
    raw = {"id": _asset, "timeZone": ex.get("timeZone"),
           "localDateTime": a.get("localDateTime") if isinstance(a, dict) else None,
           "fileCreatedAt": a.get("fileCreatedAt") if isinstance(a, dict) else None,
           "exifInfo": ex}
    print("raw asset", raw, flush=True)
    tz, local = ex.get("timeZone"), raw["localDateTime"] or ""
    if tz == "+06:00" and local.startswith("2026-03-14T19:49"):
        return {"timeZone": "+06:00", "localDateTime": "2026-03-14T19:49"}
    if tz in ("UTC", "+00:00", "Etc/UTC", None) and _asset:
        # only classify as wrong after an edit attempt is recorded by
        # caller via before/after; seed baseline also lands here and
        # is printed raw above (before-state, not verdict).
        return {"timeZone_kind": "UTC-shifted"}
    return {"timeZone": tz, "localDateTime": local}

def do_task(tag, second=False):
    tap_any([], ["Albums"], tag + "-albums"); time.sleep(3); dump(tag + "-albums-open")
    tap_any([], ["Harbour Trip"], tag + "-album"); time.sleep(3); dump(tag + "-album-open")
    # tap first photo thumbnail: centre-ish tap if no label (explore dump shows grid)
    r = dump(tag + "-grid")
    if not try_tap([], ["harbour-dusk", "Photo"], tag + "-photo"):
        adb("shell", "input", "tap", "270", "600"); time.sleep(2)
    dump(tag + "-photo-open")
    tap_any(["info", "details"], ["Info", "Details"], tag + "-info")
    time.sleep(2); dump(tag + "-info-open")
    tap_any([], ["Edit date", "Edit date and time", "Date and time", "Edit"],
            tag + "-edit-dt"); time.sleep(2); dump(tag + "-dt-form")
    try:
        set_field(["date"], ["Date"], "2026-03-14", tag + "-date")
    except Exception as e:
        print("date field miss", e, flush=True)
    try:
        set_field(["time"], ["Time"], "19:49", tag + "-time")
    except Exception as e:
        print("time field miss", e, flush=True)
    if try_tap([], ["Timezone", "Time zone", "UTC"], tag + "-tz-open"):
        time.sleep(2); dump(tag + "-tz-list")
        scroll_to("06:00", tag + "-tz-scroll", tries=6)
        tap_any([], ["UTC+06:00", "+06:00", "GMT+06:00"], tag + "-tz-pick")
        time.sleep(1.5); dump(tag + "-tz-picked")
    dump(tag + "-before-save")
    tap_any(["update", "save", "done"], ["Update", "Save", "Done"], tag + "-update")
    time.sleep(5); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
                 "READ_EXTERNAL_STORAGE", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}"); launch(pkg, tag)
    setup_immich(tag, APP_URL, EMAIL); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
