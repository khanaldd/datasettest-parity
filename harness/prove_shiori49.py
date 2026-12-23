#!/usr/bin/env python3
"""shiori-49 prove harness (LOCAL PREP ONLY, not run/pushed).
Bug: Shiori Android v1.50.10 sends createArchive (camelCase); go-shiori
v1.7.2 reads create_archive, so bookmark.hasArchive stays false despite
archive requested. Fixed v1.50.20 + website: hasArchive=true.
Explore-first: MODE=explore runs one buggy arm, dumping every screen and
printing raw API keys/account-seed attempts (token never printed).
Full: buggy x3, fixed x3, second-route (minimal fields, archive only).
API seed/check: login -> Bearer token -> GET bookmarks; delete prior
example.com bookmark each arm. Archive creation is async server-side and
needs egress to https://example.com/ : poll identical window all arms.
Account seed (v1.7.2 API, explore-51275882058): POST /api/v1/auth/login
works and returns {ok,message:{token,session,expires}}, but
POST /api/v1/accounts is 404 in 1.7.2 (added later) and there is no
register route / `account` CLI. Account creation is the legacy
POST /api/accounts, which needs the legacy session id (message.session)
in X-Session-Id - NOT the JWT (JWT-as-session => 500 "session has been
expired"). So: login as documented first-run owner shiori/gopher
(auto-created on fresh DB since 1.6.0), create made-up parity via legacy
POST /api/accounts with X-Session-Id=<session> (Bearer/PUT/v1 variants as
fallbacks), then log in as parity and keep both token + session."""
import os, sys, json, time, subprocess, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
_common.dismiss_dialogs = _dismiss_anr

PORT = 12131
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
URL = "https://example.com/"
PKG = "com.desarrollodroide.pagekeeper"
CONTAINER = "parity-shiori49"
_token = None
_session = None  # legacy session id (message.session), for /api/* routes
_bm_combo = None  # cached (path, "bearer"|"session") that worked, explore-logged


def _parse(raw):
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except Exception:
        return raw[:500]

def _req(method, path, body=None, token=None, session_id=None):
    """token -> Authorization: Bearer (v1 + legacy validateSession);
    session_id -> X-Session-Id (legacy routes only; must be the legacy
    session id, not the JWT)."""
    auth = {}
    if token:
        auth["Authorization"] = "Bearer " + token
    if session_id:
        auth["X-Session-Id"] = session_id
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", **auth})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, _parse(r.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        return e.code, _parse(e.read().decode("utf-8", "ignore"))
    except Exception as e:
        return 0, str(e)[:500]

def _extract(d, keys):
    if isinstance(d, dict):
        for k in keys:
            if d.get(k):
                return d[k]
        for v in d.values():
            t = _extract(v, keys)
            if t:
                return t
    return None

def login_full(user=USER, pw=PASS):
    """POST /api/v1/auth/login -> (token, legacy_session_id), either may
    be None. Values never printed, only response keys."""
    code, d = _req("POST", "/api/v1/auth/login",
                   {"username": user, "password": pw, "remember_me": True})
    msg = d.get("message") if isinstance(d, dict) else None
    print("login", user, code,
          list(d) if isinstance(d, dict) else str(d)[:200],
          "message keys", list(msg) if isinstance(msg, dict) else type(msg).__name__,
          flush=True)
    if code != 200:
        return None, None
    return (_extract(d, ("token", "access_token", "jwt")),
            _extract(d, ("session", "sessionId", "session_id")))

def login(user=USER, pw=PASS):
    return login_full(user, pw)[0]

def ensure_account():
    global _token, _session
    if _token:
        return _token
    tok, sess = login_full()
    if tok:
        _token, _session = tok, sess
        return _token
    # Fresh DB auto-creates owner shiori/gopher at startup; retry while
    # the container warms up, then create made-up parity via legacy API.
    admin_tok = admin_sess = None
    for attempt in range(20):
        admin_tok, admin_sess = login_full("shiori", "gopher")
        if admin_tok:
            break
        time.sleep(2)
    if not admin_tok:
        raise RuntimeError("shiori seed failed: default first-run owner login "
                           "never succeeded (see explore log)")
    print("admin login ok; legacy session present:", bool(admin_sess), flush=True)
    # Diagnostic: list accounts via legacy route (usernames/owner only).
    code, d = _req("GET", "/api/accounts", session_id=admin_sess)
    rows = d.get("message") if isinstance(d, dict) else d
    print("list accounts legacy-session", code,
          [{k: r.get(k) for k in ("id", "username", "owner")}
           for r in rows] if isinstance(rows, list) else str(d)[:300],
          flush=True)
    body = {"username": USER, "password": PASS, "owner": True}
    attempts = [
        # 1.7.2 route: legacy create + legacy session id header.
        ("POST", "/api/accounts", {"session_id": admin_sess}, dict(body)),
        ("POST", "/api/accounts", {"session_id": admin_sess},
         {**body, "config": {}}),
        # Legacy validateSession also accepts Bearer JWT in some builds.
        ("POST", "/api/accounts", {"token": admin_tok}, dict(body)),
        ("POST", "/api/accounts",
         {"token": admin_tok, "session_id": admin_sess}, dict(body)),
        # Newer servers only (404 on v1.7.2, kept for pin bumps).
        ("POST", "/api/v1/accounts", {"token": admin_tok}, dict(body)),
        # Last resort, 1.6/1.7 settings-page route: legacy PUT edits the
        # caller's own account; may rename/repassword the default owner
        # to the made-up parity account (disposable DB, acceptable).
        ("PUT", "/api/accounts", {"session_id": admin_sess}, dict(body)),
    ]
    for method, path, auth, payload in attempts:
        code, d = _req(method, path, payload, **auth)
        print("create-account try", method, path, sorted(auth), code,
              list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
        tok, sess = login_full()
        if tok:
            _token, _session = tok, sess
            return _token
    raise RuntimeError("shiori account seed failed: legacy POST /api/accounts "
                       "(session/bearer) + v1/PUT fallbacks did not yield a "
                       "parity login (see explore log)")

def _auth(mode):
    return {"token": _token} if mode == "bearer" else {"session_id": _session}

def bookmarks():
    global _bm_combo
    ensure_account()
    # v1.7.2 bookmarks are legacy /api/bookmarks; auth is Bearer JWT or
    # legacy X-Session-Id=<session> (never JWT-as-session).
    combos = [_bm_combo] if _bm_combo else [
        ("/api/bookmarks", "bearer"), ("/api/bookmarks", "session"),
        ("/api/v1/bookmarks", "bearer"), ("/api/v1/bookmarks", "session")]
    for path, mode in combos:
        code, d = _req("GET", path, **_auth(mode))
        print("bookmarks try", path, mode, code,
              type(d).__name__,
              list(d)[:10] if isinstance(d, dict) else len(d) if isinstance(d, list) else str(d)[:200],
              flush=True)
        if code == 200:
            _bm_combo = (path, mode)
            rows = d if isinstance(d, list) else \
                d.get("bookmarks") or d.get("data") or d.get("results") or d.get("message") or []
            if not isinstance(rows, list):
                rows = []
            if rows and isinstance(rows[0], dict):
                print("bookmark keys", sorted(rows[0].keys()), flush=True)
            return rows
    _bm_combo = None
    raise RuntimeError("bookmarks endpoint not found (see explore log)")


def find_bookmark():
    hits = [b for b in bookmarks() if (b.get("url") or "").rstrip("/") == URL.rstrip("/")]
    print("hits", [{k: b.get(k) for k in ("id", "url", "title", "hasArchive", "has_archive", "hasEbook")} for b in hits], flush=True)
    return hits[0] if hits else None



def seed():
    ensure_account()
    for _ in range(5):
        b = find_bookmark()
        if not b:
            return get()
        bid = b["id"]
        for method, path, mode, body in [
                ("DELETE", "/api/bookmarks", "session", [bid]),
                ("DELETE", "/api/bookmarks", "bearer", [bid]),
                ("DELETE", f"/api/bookmarks/{bid}", "session", None),
                ("DELETE", f"/api/bookmarks/{bid}", "bearer", None),
                ("DELETE", f"/api/v1/bookmarks/{bid}", "bearer", None),
                ("DELETE", "/api/v1/bookmarks", "bearer", {"ids": [bid]})]:
            code, d = _req(method, path, body, **_auth(mode))
            print("delete try", path, mode, code, str(d)[:200], flush=True)
            if code in (200, 204):
                break
    if find_bookmark():
        raise RuntimeError("seed gate: prior example.com bookmark could not be "
                           "deleted (see explore log)")
    return get()


def get():
    b = find_bookmark()
    if not b:
        return {"hasArchive": None, "present": False}
    v = b.get("hasArchive", b.get("has_archive"))
    return {"hasArchive": bool(v), "present": True}


def get_settled(timeout=90):
    """Poll identical window: archive creation is async; buggy stays false."""
    t = time.time(); last = get()
    while time.time() - t < timeout:
        if last.get("hasArchive"):
            return last
        time.sleep(5); last = get()
        print("poll", round(time.time() - t), last, flush=True)
    return last


def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    set_field(["id/server", "id/url", "id/host"], ["Server", "URL", "Host", "Instance"], APP_URL, tag + "-server")
    set_field(["id/username", "id/user"], ["Username", "User"], USER, tag + "-user")
    set_field(["id/password"], ["Password"], PASS, tag + "-pass")
    back()
    tap_any(["id/login", "id/sign_in"], ["Log in", "Login", "Sign in"], tag + "-login")
    time.sleep(4)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)
    # Seed app-settings "Create archive" ON (pack: buggy manual editor has no
    # archive checkbox; the seeded default is what gets serialized wrong).
    if try_tap([], ["Settings"], tag + "-settings") or try_tap([], ["More options"], tag + "-overflow"):
        time.sleep(1.5); dump(tag + "-settings-page")
        try:
            toggle_near("Create archive", True, tag + "-archive-default")
        except Exception as e:
            print("archive-default toggle miss (explore must resolve)", e, flush=True)
        back(); time.sleep(1.5); dump(tag + "-back-home")


def do_task(tag, second=False):
    tap_any(["id/add", "id/fab"], ["Add manually", "Add", "New bookmark", "+"], tag + "-add")
    time.sleep(1.5)
    # chooser may offer manual vs share; prefer manual
    try_tap([], ["Add manually", "Manual"], tag + "-manual")
    time.sleep(1)
    set_field(["id/url"], ["URL", "Link"], URL, tag + "-url")
    archive_seen = False
    r = dump(tag + "-editor-probe")
    if any((n.get("text") or "") == "Create archive" for n in nodes(r)):
        toggle_near("Create archive", True, tag + "-archive")
        archive_seen = True
    else:
        print("editor archive checkbox absent (expected on buggy manual route)", flush=True)
    if not second:
        for label, name in [("Create ebook", "ebook"), ("publicly available", "public")]:
            try:
                toggle_near(label, True, f"{tag}-{name}")
            except Exception as e:
                print("toggle miss", label, e, flush=True)
        # 51278280517: tag set_field spliced into URL field
        # (https://example.com/ft ft...), bookmark never stored.
        # Only type tags if a distinct empty EditText exists besides URL.
        for i, t in enumerate(["parity", "reading"]):
            r = dump(f"{tag}-tagprobe{i}")
            edits = [n for n in nodes(r) if "EditText" in n.get("class", "")
                     and URL not in (n.get("text") or "")]
            if not edits:
                print("tag field absent/distinct-edit missing, skipping tags", flush=True); break
            try:
                tap_node(edits[-1]); time.sleep(0.8)
                adb("shell", "input", "text", t); time.sleep(0.8)
                tap_any([], ["Add"], f"{tag}-tagadd{i}")
            except Exception as e:
                print("tag miss", t, e, flush=True); break
    print(tag, "editor archive checkbox seen:", archive_seen, flush=True)
    r = dump(tag + "-url-verify")
    vals = [(n.get("text") or "") for n in nodes(r) if "EditText" in n.get("class", "")]
    print("url verify", vals, flush=True)
    if URL not in vals:
        set_field(["id/url"], ["URL", "Link"], URL, tag + "-url-fix")
    hide_kb()
    tap_any(["id/save", "id/done"], ["Save", "Done"], tag + "-save")
    time.sleep(3)
    dump(tag + "-after-save")


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    after = get_settled(); print(tag, "after", after, flush=True)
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
