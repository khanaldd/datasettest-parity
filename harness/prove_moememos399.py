#!/usr/bin/env python3
"""moememos-399 prove harness (LOCAL PREP ONLY, not run/pushed).
Bug: MoeMemos 2.0.5 posting a memo with an image uploads it twice against
Memos 0.30.0 (1 attached + 1 unlinked orphan). Fixed 2.0.6 + website: 1/0.
Explore-first: MODE=explore runs one buggy arm, dumping every screen
(incl. photo picker) and printing raw API shapes (token never printed).
Full: buggy x3, fixed x3, second-route (attach image before typing text).
API seed/check: each arm resets the pinned compose volume (down -v/up),
creates the first made-up user via POST /api/v1/users (Memos 0.30.0 has no
/api/v1/auth/signup - explore log 404), signs in with passwordCredentials
for a Bearer accessToken, optionally mints a PAT, then counts attachments
via GET /api/v1/attachments (paginated)."""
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



def _find_token(d):
    if isinstance(d, dict):
        for k in ("accessToken", "personalAccessToken", "access_token", "token"):
            if isinstance(d.get(k), str) and d[k]:
                return d[k]
        for v in d.values():
            t = _find_token(v)
            if t:
                return t
    return None


def ensure_account():
    global _token, _user_id
    if _token:
        return _token
    # 1) Create first user (fresh volume per arm). Retry while the freshly
    #    reset container warms up: health "/" can answer before the API does.
    bodies = [{"username": USER, "password": PASS},
              {"username": USER, "password": PASS, "role": "ADMIN", "state": "NORMAL"},
              {"user": {"username": USER, "password": PASS, "role": "ADMIN", "state": "NORMAL"}}]
    created = False
    for attempt in range(30):
        for body in bodies:
            try:
                code, d, _ = _req("POST", "/api/v1/users", body)
            except Exception as e:
                print("create-user attempt", attempt, "conn fail", e, flush=True)
                code, d = 0, ""
                break
            print("create-user attempt", attempt, code,
                  list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
            if isinstance(d, dict):
                _user_id = _user_id or d.get("name") or d.get("username")
            if code in (200, 201) or "already" in str(d).lower():
                created = True
                break
            if code not in (400, 404, 502, 503):
                break
        if created:
            break
        time.sleep(2)
    # 2) Sign in: 0.30 shape is passwordCredentials (log-confirmed); the
    #    response accessToken is a valid Bearer for the attachments check.
    for attempt in range(15):
        try:
            code, d, cookie = _req("POST", "/api/v1/auth/signin",
                                   {"passwordCredentials": {"username": USER, "password": PASS}})
        except Exception as e:
            print("signin attempt", attempt, "conn fail", e, flush=True); time.sleep(2); continue
        print("signin attempt", attempt, code,
              list(d) if isinstance(d, dict) else str(d)[:200],
              "cookie" if cookie else "no-cookie", flush=True)
        if isinstance(d, dict) and isinstance(d.get("user"), dict):
            _user_id = _user_id or d["user"].get("name") or d["user"].get("username")
        tok = _find_token(d)
        if tok:
            _token = tok
            break
        time.sleep(2)
    if not _token:
        raise RuntimeError("memos account seed failed: create-user/signin "
                           "produced no accessToken (see explore log)")
    # 3) Optional PAT mint (authenticated, correct parent users/{username});
    #    non-fatal: signin token already authorises the API check, and the
    #    app arm signs in with username/password first.
    for path in (f"/api/v1/users/{USER}/accessTokens",
                 f"/api/v1/users/{USER}/personalAccessTokens"):
        for body in ({"description": "parity"},
                     {"personalAccessToken": {"description": "parity"}},
                     {"accessToken": {"description": "parity"}}):
            code, d, _ = _req("POST", path, body, token=_token)
            print("token mint try", path, code,
                  list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
            pat = _find_token(d)
            if code in (200, 201) and pat and pat != _token:
                _token = pat
                print("token mint ok via", path, flush=True)
                return _token
    print("WARN PAT mint failed on 0.30.0; using signin accessToken for API "
          "check (app token-field fallback may need explore confirmation)", flush=True)
    return _token



def attachments():
    ensure_account()
    rows, page_token = [], ""
    for page in range(20):
        path = "/api/v1/attachments?pageSize=100" + (f"&pageToken={page_token}" if page_token else "")
        code, d, _ = _req("GET", path, token=_token)
        print("attachments try", path, code,
              list(d) if isinstance(d, dict) else type(d).__name__, flush=True)
        if code != 200:
            raise RuntimeError(f"attachments endpoint failed code={code} (see explore log)")
        batch = d if isinstance(d, list) else d.get("attachments") or d.get("data") or []
        if batch:
            print("attachment keys", sorted(batch[0].keys()), flush=True)
        rows += batch
        page_token = d.get("nextPageToken") if isinstance(d, dict) else None
        if not page_token:
            return rows
    return rows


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


def _exact_node(r, labels):
    for lab in labels:
        hit = [n for n in nodes(r)
               if (n.get("text") or "").strip().lower() == lab.lower()
               or (n.get("content-desc") or "").strip().lower() == lab.lower()]
        if hit:
            return hit[0]
    return None


def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    # Explore 51275891342: first run is an account-type chooser
    # ("Add Local Account" / "Add Memos Account"), no fields yet. Tap
    # "Add Memos Account" FIRST (exact text only -- never the local
    # account, and never a substring match on its description line).
    chooser = _exact_node(r, ["Add Memos Account"])
    if chooser is not None:
        print("tap Add Memos Account", chooser.get("bounds"), flush=True)
        tap_node(chooser)
        # Poll for the server form to appear; dump each state so the
        # next explore log shows the form even if it never arrives.
        for i in range(10):
            time.sleep(1.5)
            r = dump(f"{tag}-after-add-memos-{i}")
            print("AFTER ADD MEMOS UI", texts(r), flush=True)
            if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
                break
            again = _exact_node(r, ["Add Memos Account"])
            if again is not None and i in (2, 5):
                print("chooser still shown, re-tap Add Memos Account", flush=True)
                tap_node(again)
        else:
            raise RuntimeError("no server form after Add Memos Account ui="
                               + str(texts(r)))
    set_field(["id/host", "id/server", "id/url"],
              ["Host", "Server URL", "Memos server", "Server", "URL", "Instance"],
              APP_URL, tag + "-server")
    # Username/password only if those labels are actually on screen:
    # set_field_by_label otherwise falls back to the first EditText and
    # would overwrite the host field on a token-only form.
    r = dump(tag + "-setup-fields"); print("SETUP FIELDS UI", texts(r), flush=True)
    # NB: `is not None`, not truthiness -- a childless XML Element is falsy.
    if _exact_node(r, ["Username", "User name"]) is not None or find(r, rid="id/username"):
        set_field(["id/username"], ["Username"], USER, tag + "-user")
        set_field(["id/password"], ["Password"], PASS, tag + "-pass")
    else:
        print("no username field, trying token field", flush=True)
        set_field(["id/token", "id/access_token"], ["Token", "Access token"],
                  ensure_account(), tag + "-token")
    back()
    # Exact-label login tap only: substring "Connect" would match the
    # chooser description "Connect to a Memos server to sync data.".
    r = dump(tag + "-login-probe"); print("LOGIN UI", texts(r), flush=True)
    btn = None
    for rid in ["id/login", "id/sign_in", "id/add_account", "id/connect"]:
        hit = find(r, rid=rid)
        if hit:
            btn = hit[0]; break
    if btn is None:
        btn = _exact_node(r, ["Log in", "Login", "Sign in", "Sign In",
                              "Add Account", "Add account", "Connect",
                              "Continue", "Next", "Save", "Done"])
    if btn is None:
        raise RuntimeError("no login button ui=" + str(texts(r)))
    tap_node(btn)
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
