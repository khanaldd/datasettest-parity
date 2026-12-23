#!/usr/bin/env python3
"""moememos-399 prove harness (LOCAL PREP ONLY, not run/pushed).
Bug: MoeMemos 2.0.5 posting a memo with an image uploads it twice against
Memos 0.30.0 (1 attached + 1 unlinked orphan). Fixed 2.0.6 + website: 1/0.
Explore-first: MODE=explore runs one buggy arm, dumping every screen
(incl. photo picker) and printing raw API shapes (token never printed).
Full: buggy x3, fixed x3, second-route (attach image before typing text).
API seed/check: each arm resets the pinned compose volume (down -v/up),
signs up the made-up user, mints an access token, then counts attachments
via GET /api/v1/attachments. Endpoint/body shapes for 0.30.0 are tried in
order and logged; explore run confirms which shape is real."""
import os, sys, json, time, struct, subprocess, urllib.request, urllib.error, zlib
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT = 12132
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
PKG = "me.mudkip.moememos"
IMG = "parity-image.png"
_token = None
_user_id = None


def compose_path():
    here = os.path.dirname(os.path.abspath(__file__))
    for p in [os.path.join(here, "..", "cases", "moememos-399", "docker", "compose.yml"),
              os.path.join(os.getcwd(), "cases", "moememos-399", "docker", "compose.yml"),
              os.path.join(os.getcwd(), "batch-misc", "cases", "moememos-399", "docker", "compose.yml")]:
        if os.path.exists(p):
            return os.path.normpath(p)
    raise RuntimeError("compose.yml not found from " + here)


def _req(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json",
                 **({"Authorization": "Bearer " + token} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode("utf-8", "ignore")
            return r.status, json.loads(raw) if raw else {}, r.headers.get("Set-Cookie", "")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:500], ""


def wait_health(timeout=120):
    t = time.time()
    while time.time() - t < timeout:
        try:
            with urllib.request.urlopen(BASE + "/", timeout=5) as r:
                if r.status < 500:
                    return
        except Exception:
            pass
        time.sleep(2)
    raise RuntimeError("memos health timeout")


def reset_server():
    global _token, _user_id
    _token = None; _user_id = None
    cp = compose_path()
    for args in [["docker", "compose", "-f", cp, "down", "-v"],
                 ["docker", "compose", "-f", cp, "up", "-d"]]:
        r = subprocess.run(args, capture_output=True, text=True)
        print("compose", args[-2:], r.returncode, (r.stdout + r.stderr)[-500:], flush=True)
    wait_health()


def ensure_account():
    global _token, _user_id
    if _token:
        return _token
    code, d, _ = _req("POST", "/api/v1/auth/signup", {"username": USER, "password": PASS})
    print("signup", code, list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
    if isinstance(d, dict):
        _user_id = d.get("id") or d.get("name")
    for body in [{"passwordCredentials": {"username": USER, "password": PASS}},
                 {"username": USER, "password": PASS}]:
        code, d, cookie = _req("POST", "/api/v1/auth/signin", body)
        print("signin", code, list(d) if isinstance(d, dict) else str(d)[:200],
              "cookie" if cookie else "no-cookie", flush=True)
        if isinstance(d, dict):
            _user_id = _user_id or d.get("id") or d.get("name")
            if d.get("accessToken") or d.get("token"):
                _token = d.get("accessToken") or d.get("token"); return _token
    # mint a personal access token (name forms vary by version)
    for who in [str(_user_id), f"users/{_user_id}", USER]:
        for path, body in [(f"/api/v1/users/{who}/accessTokens", {"description": "parity"}),
                           (f"/api/v1/{who}/accessTokens", {"description": "parity"})]:
            code, d, _ = _req("POST", path, body)
            print("token mint try", path, code, list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
            if isinstance(d, dict) and (d.get("accessToken") or d.get("token")):
                _token = d.get("accessToken") or d.get("token"); return _token
    raise RuntimeError("memos account/token seed failed (see explore log)")


def attachments():
    ensure_account()
    for path in ["/api/v1/attachments?pageSize=100", "/api/v1/attachments"]:
        code, d, _ = _req("GET", path, token=_token)
        print("attachments try", path, code, list(d) if isinstance(d, dict) else type(d).__name__, flush=True)
        if code == 200:
            rows = d if isinstance(d, list) else d.get("attachments") or d.get("data") or []
            if rows:
                print("attachment keys", sorted(rows[0].keys()), flush=True)
            return rows
    raise RuntimeError("attachments endpoint failed (see explore log)")


def seed():
    reset_server(); ensure_account()
    return get()


def get():
    rows = [a for a in attachments()
            if IMG in str(a.get("filename") or a.get("name") or "")]
    def linked(a):
        return bool(a.get("memoId") or a.get("memo_id") or a.get("memo"))
    out = {"total": len(rows), "unlinked": sum(1 for a in rows if not linked(a))}
    print("counts", out, [{k: a.get(k) for k in ("name", "filename", "memoId", "memo")} for a in rows], flush=True)
    return out


def make_png(path):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes([200, 60, 60]) * 64 for _ in range(64))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    open(path, "wb").write(png)
    return path


def push_image(tag):
    evid = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(evid, exist_ok=True)
    local = make_png(os.path.join(evid, IMG))
    adb("shell", "mkdir", "-p", "/sdcard/Pictures")
    r = adb("push", local, f"/sdcard/Pictures/{IMG}")
    print("push image", r.stdout, r.stderr, flush=True)
    adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
        "-d", f"file:///sdcard/Pictures/{IMG}")
    time.sleep(2)


def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    set_field(["id/host", "id/server", "id/url"], ["Host", "Server", "URL", "Instance"], APP_URL, tag + "-server")
    # username/password login if offered, else access-token field
    try:
        set_field(["id/username"], ["Username"], USER, tag + "-user")
        set_field(["id/password"], ["Password"], PASS, tag + "-pass")
    except Exception as e:
        print("user/pass fields miss, trying token field", e, flush=True)
        set_field(["id/token", "id/access_token"], ["Token", "Access token"], ensure_account(), tag + "-token")
    back()
    tap_any(["id/login", "id/sign_in"], ["Log in", "Login", "Sign in", "Connect"], tag + "-login")
    time.sleep(5)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)


def attach_image(tag):
    tap_any([], ["Attach", "Image", "Add image", "Photo"], tag + "-attach")
    time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER UI", texts(r), flush=True)
    # photo picker: tap the parity image by name if shown, else first thumbnail
    if find(r, substr="parity"):
        tap_text("parity", tag + "-pick", timeout=5)
    else:
        thumbs = [n for n in nodes(r) if n.get("clickable") == "true"
                  and "ImageView" in n.get("class", "")]
        print("picker thumbs", len(thumbs), flush=True)
        if not thumbs:
            raise RuntimeError("photo picker: no image found ui=" + str(texts(r)))
        tap_node(thumbs[0])
    time.sleep(2)
    # some pickers need a confirm/Add step
    try_tap([], ["Add", "Done", "Select"], tag + "-pick-confirm")
    time.sleep(1.5)
    r = dump(tag + "-attached"); print("ATTACHED UI", texts(r), flush=True)


def do_task(tag, second=False):
    tap_any(["id/compose", "id/fab", "id/add"], ["Compose", "New memo", "Write", "+"], tag + "-compose")
    time.sleep(2)
    if second:
        attach_image(tag)
    set_field(["id/content", "id/editor", "id/text"], ["Memo", "Content", "What's on your mind"],
              "Parity journal entry #parity", tag + "-text")
    if not second:
        attach_image(tag)
    back()
    tap_any(["id/post", "id/save", "id/send"], ["Post", "Save", "Publish", "Send"], tag + "-post")
    time.sleep(6)  # allow sync/upload to settle before API count
    dump(tag + "-after-post")


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); push_image(tag); launch(PKG, tag); setup_account(tag)
    do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


def main():
    mode = os.environ.get("MODE", "full")
    buggy, fixed = os.environ["BUGGY_APK"], os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"), "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
