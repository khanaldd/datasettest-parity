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
    # 51435904678: app ANR at login; seed user had
    # shouldChangePassword=true/isOnboarded=false. Clear both via API
    # so app goes straight to timeline (setup, not journey).
    uid = out.get("userId") if isinstance(out, dict) else None
    for meth, path, body in [
            ("POST", "/api/users/me/onboarding", {"isOnboarded": True}),
            ("PUT", "/api/users/me", {"shouldChangePassword": False}),
            ("PUT", f"/api/users/{uid}", {"shouldChangePassword": False,
                                          "isOnboarded": True})]:
        try:
            code2, out2 = c.json(meth, path, body)
            print("onboard clear", meth, path, code2,
                  str(out2)[:200] if not isinstance(out2, dict) else
                  {k: out2.get(k) for k in ("shouldChangePassword", "isOnboarded")},
                  flush=True)
        except Exception as e:
            print("onboard clear miss", meth, path, e, flush=True)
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
    if tz in ("+06:00", "UTC+6", "Asia/Dhaka") and local.startswith("2026-03-14T19:49"):
        return {"timeZone": "+06:00", "localDateTime": "2026-03-14T19:49"}
    if tz in ("UTC", "UTC+0", "+00:00", "Etc/UTC", None) and _asset:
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
        adb("shell", "input", "tap", "130", "1650")  # 51471844560 thumb at (130,1650)
        time.sleep(2)
    dump(tag + "-photo-open")
    if not try_tap(["info", "details"], ["Info", "Details"], tag + "-info"):
        adb("shell", "input", "tap", "1015", "200")  # overflow menu
        time.sleep(2); dump(tag + "-overflow")
        try_tap([], ["Info"], tag + "-info-menu")
    time.sleep(2); dump(tag + "-info-open")
    tap_any([], ["GMT", "Edit date", "Edit date and time", "Date and time"],
            tag + "-edit-dt"); time.sleep(2); dump(tag + "-dt-form")
    # Date/time already 14-03-2026 07:49 PM in dialog; only timezone
    # changes. Tap timezone field, type Dhaka, pick suggestion.
    if try_tap([], ["Timezone", "Africa/Abidjan"], tag + "-tz-open"):
        time.sleep(2); dump(tag + "-tz-list")
        adb("shell", "input", "tap", "540", "905"); time.sleep(1)
        for ch in "Dhaka":
            adb("shell", "input", "text", ch); time.sleep(0.3)
        time.sleep(2); dump(tag + "-tz-typed")
        if not try_tap([], ["Asia/Dhaka (+06:00)"], tag + "-tz-pick"):
            adb("shell", "input", "tap", "540", "1050")
        time.sleep(1.5); dump(tag + "-tz-picked")
    dump(tag + "-before-save")
    tap_any(["update", "save", "done"], ["Update", "Save", "Done"], tag + "-update")
    time.sleep(5); dump(tag + "-after-save")

def _type_slow(value):
    for ch in str(value):
        adb("shell", "input", "text", "%s" if ch == " " else ch)
        time.sleep(0.3)
    time.sleep(1)


def _dump_anr(tag, tries=4):
    """51447804975: ANR already at server Next. Tap Wait, settle,
    re-dump; bounded so ANR cannot burn an hour."""
    r = dump(tag)
    for i in range(tries):
        if not find(r, substr="isn't responding"):
            return r
        print("ANR at", tag, "wait", i, flush=True)
        # Launcher/SystemUI ANR: Close app unblocks (51458597066)
        title = " ".join((n.get("text") or "") for n in nodes(r))
        if "Launcher" in title or "System UI" in title:
            close = exact_nodes(r, "Close app")
            if close:
                tap_node(close[0]); time.sleep(10)
                r = dump(f"{tag}-anr-close{i}"); continue
        wait = exact_nodes(r, "Wait")
        if wait:
            tap_node(wait[0])
        else:
            adb("shell", "input", "tap", "540", "1363")
        time.sleep(20)
        r = dump(f"{tag}-anr{i}")
    return r


def setup_26280(tag):
    """Bounded login: 51435904678 ANR loop burned 55min in shared
    setup (dump ~3min under ANR x16). Long settle, max 6 dumps."""
    r = _dump_anr(tag + "-immich-setup0"); print("IMMICH SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    for step in range(6):
        r = _dump_anr(f"{tag}-immich-server{step}"); r = dismiss_dialogs(r, tag)
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        print("IMMICH SERVER", step, texts(r), flush=True)
        if edits and (edits[0].get("text") or "") == APP_URL:
            break
        if edits:
            try:
                set_field(["server", "url"], ["Server URL", "Server", "URL"],
                          APP_URL, tag + "-immich-server-field")
            except Exception as e:
                print("immich server set_field miss", e, flush=True)
                tap_node(edits[0]); time.sleep(1); clear_field(); type_value(APP_URL)
            break
        if exact_nodes(r, "Next"):
            adb("shell", "input", "tap", "540", "980"); time.sleep(2)
        else:
            time.sleep(3)
    hide_kb()
    r = _dump_anr(tag + "-immich-server-filled")
    print("IMMICH SERVER FILLED", texts(r), flush=True)
    for _try in range(3):
        nxt = exact_nodes(r, "Next")
        if nxt:
            x, y = center(nxt[0]); adb("shell", "input", "tap", str(x), str(y))
            break
        if exact_nodes(r, "Login"):
            break
        time.sleep(10); r = _dump_anr(tag + f"-immich-next-retry{_try}")
    else:
        raise RuntimeError(f"immich next gate ui={texts(r)}")
    time.sleep(5)
    r = _dump_anr(tag + "-immich-creds")
    print("IMMICH CREDS", texts(r), flush=True)
    login = exact_nodes(r, "Login")
    if not login:
        raise RuntimeError(f"immich creds gate: no Login ui={texts(r)}")
    ly = center(login[0])[1]
    adb("shell", "input", "tap", "540", str(ly - 347)); time.sleep(1.5)
    _type_slow(EMAIL); time.sleep(1)
    adb("shell", "input", "keyevent", "KEYCODE_TAB"); time.sleep(1)
    _type_slow(PASS); time.sleep(1)
    hide_kb(); time.sleep(1)
    r = _dump_anr(tag + "-immich-creds-filled")
    print("IMMICH CREDS FILLED", texts(r), flush=True)
    tap_any([], ["Login"], tag + "-immich-login")
    time.sleep(45)  # first-login sync; avoid ANR dump storm
    for i in range(6):
        r = _dump_anr(f"{tag}-immich-after{i}")
        print("IMMICH AFTER", i, texts(r), flush=True)
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if "Invalid Email" in t or "Incorrect" in t:
            raise RuntimeError(f"immich login rejected ui={texts(r)}")
        if find(r, substr="isn't responding"):
            wait = exact_nodes(r, "Wait")
            if wait:
                tap_node(wait[0])
            time.sleep(30); continue
        r = dismiss_dialogs(r, tag)
        if exact_nodes(r, "Login"):
            if i == 2:
                tap_any([], ["Login"], tag + "-immich-login-retry")
            time.sleep(20); continue
        return r
    raise RuntimeError(f"immich login gate bounded ui={texts(r)}")


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    adb("shell", "dumpsys", "deviceidle", "whitelist", "+" + pkg)
    for perm in ("READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
                 "READ_EXTERNAL_STORAGE", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}"); launch(pkg, tag)
    try:
        setup_26280(tag)
    except RuntimeError as e:
        # Buggy v2.7.5 login ANR: clear data, relaunch, retry once.
        print(tag, "setup retry after", e, flush=True)
        adb("shell", "pm", "clear", pkg); time.sleep(3)
        launch(pkg, tag + "-retry"); time.sleep(15)
        setup_26280(tag + "-retry")
    time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
