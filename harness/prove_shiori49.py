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
Account seed: POST /api/v1/auth/login as parity; if absent, log in as the
documented first-run owner shiori/gopher (auto-created on a fresh DB since
1.6.0; v1.7.2 has no register route and no `account` CLI - explore log) and
create parity via POST /api/v1/accounts, then log in as parity."""
import os, sys, json, time, subprocess, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT = 12131
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
URL = "https://example.com/"
PKG = "com.desarrollodroide.pagekeeper"
CONTAINER = "parity-shiori49"
_token = None
_bm_combo = None  # cached (path, session-header?) that worked, explore-logged


def _req(method, path, body=None, token=None, session=False):
    auth = {}
    if token:
        auth = {"X-Session-Id": token} if session else {"Authorization": "Bearer " + token}
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", **auth})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode("utf-8", "ignore")
            return r.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")[:500]


def _extract_token(d):
    if isinstance(d, dict):
        for k in ("token", "access_token", "jwt"):
            if d.get(k):
                return d[k]
        for v in d.values():
            t = _extract_token(v)
            if t:
                return t
    return None



def login(user=USER, pw=PASS):
    """Single real v1.7.2 route; returns token or None (never printed)."""
    try:
        code, d = _req("POST", "/api/v1/auth/login",
                       {"username": user, "password": pw, "remember_me": True})
    except Exception as e:
        print("login", user, "conn fail", e, flush=True)
        return None
    print("login", user, code, list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
    return _extract_token(d) if code == 200 else None


def ensure_account():
    global _token
    if _token:
        return _token
    tok = login()
    if tok:
        _token = tok
        return _token
    # No register endpoint and no `account` CLI in v1.7.2 (log-confirmed).
    # Fresh DB auto-creates owner shiori/gopher at startup; retry while the
    # container warms up, then create the made-up parity account via API.
    admin = None
    for attempt in range(20):
        admin = login("shiori", "gopher")
        if admin:
            break
        time.sleep(2)
    if not admin:
        raise RuntimeError("shiori seed failed: default first-run owner login "
                           "never succeeded (see explore log)")
    for path, session, body in [
            ("/api/v1/accounts", False, {"username": USER, "password": PASS, "owner": True}),
            ("/api/v1/accounts", False, {"username": USER, "password": PASS}),
            ("/api/accounts", True, {"username": USER, "password": PASS, "owner": True})]:
        code, d = _req("POST", path, body, token=admin, session=session)
        print("create-account try", path, "session" if session else "bearer", code,
              list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
        tok = login()
        if tok:
            _token = tok
            return _token
    raise RuntimeError("shiori account seed failed: POST accounts did not yield "
                       "a parity login (see explore log)")



def bookmarks():
    global _bm_combo
    ensure_account()
    combos = [_bm_combo] if _bm_combo else [
        ("/api/bookmarks", False), ("/api/bookmarks", True),
        ("/api/v1/bookmarks", False), ("/api/v1/bookmarks", True)]
    for path, session in combos:
        code, d = _req("GET", path, token=_token, session=session)
        print("bookmarks try", path, "session" if session else "bearer", code,
              type(d).__name__,
              list(d)[:10] if isinstance(d, dict) else len(d) if isinstance(d, list) else str(d)[:200],
              flush=True)
        if code == 200:
            _bm_combo = (path, session)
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
        for method, path, session, body in [
                ("DELETE", f"/api/v1/bookmarks/{bid}", False, None),
                ("DELETE", f"/api/bookmarks/{bid}", False, None),
                ("DELETE", f"/api/bookmarks/{bid}", True, None),
                ("DELETE", "/api/bookmarks", True, [bid]),
                ("DELETE", "/api/bookmarks", False, [bid]),
                ("DELETE", "/api/v1/bookmarks", False, {"ids": [bid]})]:
            code, d = _req(method, path, body, token=_token, session=session)
            print("delete try", path, "session" if session else "bearer", code,
                  str(d)[:200], flush=True)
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
    try:
        toggle_near("Create archive", True, tag + "-archive")
        archive_seen = True
    except Exception as e:
        print("editor archive checkbox absent (expected on buggy manual route)", e, flush=True)
    if not second:
        for label, name in [("Create ebook", "ebook"), ("publicly available", "public")]:
            try:
                toggle_near(label, True, f"{tag}-{name}")
            except Exception as e:
                print("toggle miss", label, e, flush=True)
        for i, t in enumerate(["parity", "reading"]):
            try:
                set_field(["id/tag", "id/tags"], ["Add Tag", "Tag", "Tags"], t, f"{tag}-tag{i}")
                tap_any([], ["Add"], f"{tag}-tagadd{i}")
            except Exception as e:
                print("tag miss", t, e, flush=True); break
    print(tag, "editor archive checkbox seen:", archive_seen, flush=True)
    back()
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
