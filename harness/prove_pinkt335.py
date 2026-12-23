#!/usr/bin/env python3
"""pinkt-335 prove harness (LOCAL PREP ONLY, not run/pushed).
Bug: Pinkt 3.1.1 "Remove from Read Later" does not send unread=false to
linkding 1.36.0, so bookmark.unread stays true. Fixed 3.2.0 + website: false.
Explore-first: MODE=explore runs one buggy arm, dumping every screen and
printing raw API responses (token value never printed). Full: buggy x3,
fixed x3, second-route (edit-form toggle off instead of long-press remove).
API seed/check: linkding REST /api/bookmarks/ (Token auth; token scraped
from the made-up superuser's Integrations settings page at seed time,
kept in memory / evidence state file only, never printed)."""
import os, sys, json, time, re, urllib.request, urllib.parse, http.cookiejar
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT = 12130
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
URL = "https://example.com/parity-pinkt-335"
TITLE = "Parity Pinkt 335"
PKG = "com.fibelatti.pinboard"
_token = None


def _opener():
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj)), cj


def _login_session():
    op, cj = _opener()
    html = op.open(BASE + "/login/", timeout=20).read().decode("utf-8", "ignore")
    m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html)
    data = urllib.parse.urlencode({"csrfmiddlewaretoken": m.group(1) if m else "",
                                   "username": USER, "password": PASS}).encode()
    req = urllib.request.Request(BASE + "/login/", data=data,
                                 headers={"Referer": BASE + "/login/"})
    op.open(req, timeout=20).read()
    return op, cj


def api_token():
    global _token
    if _token:
        return _token
    op, _ = _login_session()
    for path in ["/settings/integrations", "/settings/integrations/", "/settings/general"]:
        try:
            html = op.open(BASE + path, timeout=20).read().decode("utf-8", "ignore")
            print("seed page", path, len(html), flush=True)
            # linkding shows the API token in a readonly input / code block
            for pat in [r'value="([0-9a-f]{40})"', r'>([0-9a-f]{40})<', r'token[^0-9a-f]{0,40}([0-9a-f]{40})']:
                m = re.search(pat, html, re.I)
                if m:
                    _token = m.group(1); return _token
        except Exception as e:
            print("seed page fail", path, e, flush=True)
    raise RuntimeError("linkding API token not found on settings pages (explore dumps needed)")


def api(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Token " + api_token(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read().decode("utf-8", "ignore")
        return json.loads(raw) if raw else {}


def find_bookmark():
    d = api("GET", "/api/bookmarks/?limit=100")
    rows = d.get("results", d if isinstance(d, list) else [])
    hits = [b for b in rows if b.get("url") == URL or b.get("title") == TITLE]
    print("bookmarks total", len(rows), "hits", [{k: b.get(k) for k in ("id", "url", "title", "unread", "tag_names")} for b in hits], flush=True)
    return hits[0] if hits else None


def seed():
    """Delete any prior parity bookmark so each arm starts identical."""
    for _ in range(5):
        b = find_bookmark()
        if not b:
            break
        api("DELETE", f"/api/bookmarks/{b['id']}/")
    return get()


def get():
    b = find_bookmark()
    if not b:
        return {"unread": None, "present": False}
    return {"unread": bool(b.get("unread")), "present": True}


def setup_account(tag):
    """Pinkt first-run: pick Linkding, enter server URL + API token."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    try_tap([], ["Linkding"], tag + "-pick-linkding")
    time.sleep(1.5)
    set_field(["id/url", "id/server_url", "id/instance_url"], ["URL", "Server", "Instance", "Linkding URL"],
              APP_URL, tag + "-server")
    set_field(["id/token", "id/api_token", "id/password"], ["Token", "API token", "Password"],
              api_token(), tag + "-token")
    back()
    tap_any(["id/login", "id/save", "id/done"], ["Log in", "Login", "Sign in", "Save", "Continue", "Done"],
            tag + "-login")
    time.sleep(4)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)


def create_bookmark(tag):
    tap_any(["id/add", "id/fab", "id/add_bookmark"], ["Add bookmark", "Add", "New bookmark"], tag + "-add")
    time.sleep(1.5)
    set_field(["id/url"], ["URL", "Link"], URL, tag + "-url")
    set_field(["id/title"], ["Title"], TITLE, tag + "-title")
    try:
        set_field(["id/description", "id/notes"], ["Description", "Notes"], "Read later removal check", tag + "-desc")
    except Exception as e:
        print("desc field optional miss", e, flush=True)
    # tags: type + confirm each if a tags field exists
    for i, t in enumerate(["parity", "readlater"]):
        try:
            set_field(["id/tags", "id/tag"], ["Tags", "Tag"], t, f"{tag}-tag{i}")
            adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(0.8)
        except Exception as e:
            print("tag field miss", t, e, flush=True); break
    toggle_near("Read later", True, tag + "-readlater-on")
    back()
    tap_any(["id/save", "id/done"], ["Save", "Add bookmark", "Done"], tag + "-save")
    time.sleep(3)
    r = dump(tag + "-after-create"); print("AFTER CREATE", texts(r), flush=True)
    mid = get(); print(tag, "mid (expect unread=true)", mid, flush=True)
    if mid != {"unread": True, "present": True}:
        raise RuntimeError(f"create did not store unread=true: {mid}")


def do_task(tag, second=False):
    create_bookmark(tag)
    if not second:
        long_press_text(TITLE, tag + "-longpress")
        tap_any([], ["Remove from Read Later", "Remove from read later", "Mark as read"], tag + "-remove")
    else:
        # second route: open edit form, toggle Read later off, save
        long_press_text(TITLE, tag + "-longpress2")
        tap_any([], ["Edit"], tag + "-edit")
        time.sleep(1.5)
        toggle_near("Read later", False, tag + "-readlater-off")
        back()
        tap_any(["id/save", "id/done"], ["Save", "Done"], tag + "-save2")
    time.sleep(3)
    dump(tag + "-after-remove")


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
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
