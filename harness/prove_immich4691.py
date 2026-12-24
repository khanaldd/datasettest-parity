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
        print("seed reset PUT", a, c.json("PUT", f"/api/asset/{a}", {"description": ""})[0], flush=True)
    # API round-trip probe (before app install): proves server endpoint
    # accepts description updates; reset to empty after (bug needs NEW).
    print("api probe PUT", c.json("PUT", f"/api/asset/{_assets[0]}", {"description": "probe4691"})[0], flush=True)
    print("api probe GET", get(), flush=True)
    print("api probe reset", c.json("PUT", f"/api/asset/{_assets[0]}", {"description": ""})[0], get(), flush=True)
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

def _type_slow(value):
    """51448958940: adb input text dropped chars (parit@xample).
    Char-by-char at human speed; still typed once, no correction."""
    for ch in str(value):
        adb("shell", "input", "text", "%s" if ch == " " else ch)
        time.sleep(0.35)
    time.sleep(1)


def _type_keys(text):
    """51463987005: adb input text produced nothing in description
    field. Real keyevents, once, no correction."""
    codes = {c: 29 + i for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")}
    for ch in text:
        if ch == " ":
            adb("shell", "input", "keyevent", "62")
        elif ch.isupper():
            adb("shell", "input", "keycombination", "59", str(codes[ch.lower()]))
        else:
            adb("shell", "input", "keyevent", str(codes[ch]))
        time.sleep(0.35)
    time.sleep(1)


def describe(tag, idx, text):
    if not try_tap(["info", "details"], ["Info", "Details"], f"{tag}-info{idx}"):
        # 51454103880: info icon top-right unlabeled (1015,200)
        adb("shell", "input", "tap", "1015", "200")
    time.sleep(2); dump(f"{tag}-info{idx}-open")
    if not try_tap(["description"], ["Description", "Add a description", "Add description..."],
                   f"{tag}-desc{idx}-field"):
        # 51461383020: info sheet, "Add description..." at ~(180,1960)
        adb("shell", "input", "tap", "300", "1960")
    time.sleep(1.5); dump(f"{tag}-desc{idx}-empty")
    time.sleep(3); _type_keys(text); dump(f"{tag}-desc{idx}-typed")  # once only
    dump(f"{tag}-desc{idx}-before-save")
    # Diagnostic save-trigger ladder (51511968245: 7 prior triggers all
    # left server empty; field clears locally). Check API after EACH
    # distinct action, stop at first that saves, log its name.
    def _saved(step):
        time.sleep(4); dump(f"{tag}-desc{idx}-try-{step}")
        d = get()["descriptions"][idx]
        print(f"SAVE-LADDER {tag} desc{idx} step={step} server={d!r}", flush=True)
        return bool(d)
    def _key(code): adb("shell", "input", "keyevent", str(code))
    def _tap(x, y): adb("shell", "input", "tap", str(x), str(y))
    ladder = [
        ("wait", lambda: time.sleep(6)),
        ("tab", lambda: _key(61)),
        ("dpad-down", lambda: _key(20)),
        ("esc", lambda: _key(111)),
        ("enter", lambda: _key(66)),
        ("tap-date", lambda: _tap(300, 950)),
        ("tap-details", lambda: _tap(100, 1170)),
        ("tap-filename", lambda: _tap(540, 1300)),
        ("ime-chevron", lambda: _tap(110, 2330)),
        ("tap-scrim", lambda: _tap(540, 500)),
        ("info-toggle", lambda: _tap(1015, 200)),
        ("info-reopen", lambda: _tap(1015, 200)),
        ("drag-sheet", lambda: adb("shell", "input", "swipe", "540", "1850", "540", "2350", "600")),
        ("back1", lambda: back()),
        ("back2", lambda: back()),
    ]
    hit = None
    for step, fn in ladder:
        fn()
        if _saved(step):
            hit = step; break
    print(f"SAVE-LADDER-RESULT {tag} desc{idx} hit={hit}", flush=True)
    try:
        lc = adb("shell", "logcat", "-d", "-t", "800").stdout or ""
        keep = [ln for ln in lc.splitlines() if any(k in ln.lower() for k in ("immich", "description", "asset"))]
        print("LOGCAT", "\n".join(keep[-40:]), flush=True)
    except Exception as e:
        print("logcat err", e, flush=True)
    if hit:
        hide_kb(); time.sleep(1)
        adb("shell", "input", "swipe", "540", "1850", "540", "2350", "600")
        time.sleep(2)
    dump(f"{tag}-desc{idx}-after-save")
    print(f"desc{idx} post-ladder check", get(), flush=True)

def do_task(tag, second=False):
    order = [2, 1, 0] if second else [0, 1, 2]
    # 51446253553 actual v1.83 flow: Library -> New album card ->
    # Create album (name + Select Photos + Create top-right).
    # Add photos screen: one thumbnail per date section at x~130,
    # y~700/1110/1520, Done top-right.
    try_tap([], ["Acknowledge"], tag + "-ack"); time.sleep(1.5)
    tap_any([], ["Library"], tag + "-library"); time.sleep(3)
    r = dump(tag + "-library-open"); print("LIBRARY", texts(r), flush=True)
    tap_any([], ["New album"], tag + "-create"); time.sleep(2)
    dump(tag + "-create-form")
    set_field(["name", "title"], ["Album name", "Name", "Title"],
              "Harbour Parity4691", tag + "-album-name")
    dump(tag + "-before-save-album")
    tap_any([], ["Select Photos"], tag + "-add-photos"); time.sleep(3)
    dump(tag + "-picker")
    for i, y in enumerate([700, 1110, 1520]):
        adb("shell", "input", "tap", "130", str(y)); time.sleep(1)
        dump(f"{tag}-select{i}")
    dump(tag + "-before-save-add")
    tap_any([], ["Done"], tag + "-add-confirm"); time.sleep(3)
    dump(tag + "-after-save-add")
    tap_any([], ["Create"], tag + "-album-confirm"); time.sleep(4)
    dump(tag + "-after-save-album")
    # 51451854025: Create lands on album page (Add photos/users,
    # 3 thumbs y~860 x130/400/675, newest first: idx2,idx1,idx0).
    # Do NOT tap album title / Add photos button.
    dump(tag + "-album-open")
    seq = [0, 1, 2] if second else [2, 1, 0]
    start_x = "675" if second else "130"
    for n, idx in enumerate(seq):
        if n == 0:
            adb("shell", "input", "tap", start_x, "860"); time.sleep(2)
        else:
            swipe("right" if second else "left", f"{tag}-next{n}")
        dump(f"{tag}-photo{idx}-open")
        describe(tag, idx, DESCS[idx])
        time.sleep(1.5)
    dump(tag + "-before-save"); dump(tag + "-after-save")

def _fresh_dump(tag):
    """uiautomator dump can fail silently leaving stale /sdcard/w.xml
    (51438430183: screenshot Login, xml still Next screen). Remove
    first, retry, so stale tree is never trusted."""
    for i in range(2):
        adb("shell", "rm", "-f", "/sdcard/w.xml")
        r = dump(tag if i == 0 else f"{tag}-r{i}")
        if texts(r):
            return r
        time.sleep(2)
    return r

def setup_4691(tag):
    """51435916845/51438430183: v1.83 Flutter semantics/dump unreliable
    after navigation. Coord flow from screenshots (1080x2400):
    server field -> type URL -> Next (639,1210) -> Email (540,960)
    -> Tab -> password -> Login (540,1345)."""
    r = _fresh_dump(tag + "-setup0"); print("SETUP4691", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if edits:
        tap_node(edits[0]); time.sleep(1)
    else:
        adb("shell", "input", "tap", "540", "1016"); time.sleep(1)
    _type_slow(APP_URL); time.sleep(2)
    dump(tag + "-server-typed")
    # 51441106020: keyboard shifts Next up; coord tap missed and
    # email went into server field. Hide kb, tap Next node/coords,
    # verify Next screen gone, retry once.
    for attempt in range(3):
        hide_kb(); time.sleep(1)
        r = _fresh_dump(tag + f"-server-filled{attempt}")
        print("SERVER FILLED", attempt, texts(r), flush=True)
        nxt = exact_nodes(r, "Next")
        if nxt:
            x, y = center(nxt[0]); adb("shell", "input", "tap", str(x), str(y))
        elif exact_nodes(r, "Login"):
            break
        else:
            adb("shell", "input", "tap", "639", "1210")
        time.sleep(6)
        r = _fresh_dump(tag + f"-creds{attempt}")
        print("CREDS", attempt, texts(r), flush=True)
        if exact_nodes(r, "Login") or not exact_nodes(r, "Next"):
            break
    adb("shell", "input", "tap", "540", "960"); time.sleep(1.5)
    clear_field(); _type_slow(EMAIL); time.sleep(1)
    dump(tag + "-email-typed")
    adb("shell", "input", "keyevent", "KEYCODE_TAB"); time.sleep(1)
    dump(tag + "-pass-focus")
    _type_slow(PASS); time.sleep(1)
    dump(tag + "-creds-filled")
    adb("shell", "input", "tap", "540", "1345"); time.sleep(6)
    for i in range(16):
        r = _fresh_dump(f"{tag}-after-login{i}")
        r = dismiss_dialogs(r, tag)
        print("AFTER LOGIN", i, texts(r), flush=True)
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if "Invalid Email" in t or "Incorrect" in t:
            raise RuntimeError(f"4691 login rejected ui={texts(r)}")
        if exact_nodes(r, "Albums") or exact_nodes(r, "Photos") or "Library" in t:
            return r
        if exact_nodes(r, "Login") and i in (5, 10):
            adb("shell", "input", "tap", "540", "1345"); time.sleep(4); continue
        if i > 3 and texts(r) and not exact_nodes(r, "Login") and not exact_nodes(r, "Next"):
            return r
        time.sleep(4)
    raise RuntimeError(f"4691 login gate ui={texts(r)}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO",
                 "READ_EXTERNAL_STORAGE", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    try:
        launch(pkg, tag)
    except RuntimeError as e:
        # 51439681615: app running + screenshot fine, uiautomator
        # dump empty; coord setup does not need the tree.
        print("launch gate ignored (coord setup):", e, flush=True)
        time.sleep(4); dump(tag + "-launch-ignored")
    setup_4691(tag); time.sleep(6)
    dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
