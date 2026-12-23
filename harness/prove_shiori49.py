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
Account seed order: login existing -> register endpoint -> docker exec
account-create (help printed first). Which path works on v1.7.2 is an
explore-run question; failures raise with the attempts logged."""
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


def _req(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json",
                 **({"Authorization": "Bearer " + token} if token else {})})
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


def login():
    global _token
    if _token:
        return _token
    for path, body in [("/api/v1/auth/login", {"username": USER, "password": PASS, "remember_me": True}),
                       ("/api/v1/auth/login", {"username": USER, "password": PASS}),
                       ("/api/auth/login", {"username": USER, "password": PASS})]:
        code, d = _req("POST", path, body)
        print("login try", path, code, list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
        _token = _extract_token(d)
        if _token:
            return _token
    return None


def ensure_account():
    if login():
        return
    for path in ["/api/v1/auth/register", "/api/v1/auth/signup", "/api/auth/register"]:
        code, d = _req("POST", path, {"username": USER, "password": PASS})
        print("register try", path, code, str(d)[:200], flush=True)
        if login():
            return
    # CLI fallback inside the pinned container; print help so explore shows flags
    for args in [["docker", "exec", CONTAINER, "shiori", "account", "create", "--help"],
                 ["docker", "exec", CONTAINER, "/usr/local/bin/shiori", "account", "create", "--help"]]:
        r = subprocess.run(args, capture_output=True, text=True)
        print("cli help", args[3], r.returncode, (r.stdout + r.stderr)[:2000], flush=True)
        if r.returncode == 0:
            break
    for args in [["docker", "exec", CONTAINER, "shiori", "account", "create", "-u", USER, "-p", PASS],
                 ["docker", "exec", CONTAINER, "shiori", "account", "create", USER, PASS]]:
        r = subprocess.run(args, capture_output=True, text=True)
        print("cli create", r.returncode, (r.stdout + r.stderr)[:500], flush=True)
        if login():
            return
    raise RuntimeError("shiori account seed failed: no login/register/CLI path worked (see explore log)")


def bookmarks():
    ensure_account()
    for path in ["/api/bookmarks", "/api/v1/bookmarks", "/api/bookmarks?page=1"]:
        code, d = _req("GET", path, token=login())
        print("bookmarks try", path, code, type(d).__name__,
              list(d)[:10] if isinstance(d, dict) else len(d) if isinstance(d, list) else str(d)[:200], flush=True)
        if code == 200:
            rows = d if isinstance(d, list) else d.get("bookmarks") or d.get("data") or d.get("results") or []
            if rows:
                print("bookmark keys", sorted(rows[0].keys()), flush=True)
            return rows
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
            break
        for path in [f"/api/bookmarks/{b['id']}", f"/api/v1/bookmarks/{b['id']}"]:
            code, d = _req("DELETE", path, token=login())
            print("delete try", path, code, flush=True)
            if code in (200, 204):
                break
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
