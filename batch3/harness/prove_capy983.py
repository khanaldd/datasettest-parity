#!/usr/bin/env python3
"""capy-983 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, exactly 12
post-sign-in actions (pack gate: drawer/category/feed/Unread navigation must
genuinely occur or downgrade). Bug: re-viewed B/C toggled back unread on
Miniflux via Reader API edit-tag. Right: A-D all read.
Seed each arm: delete+recreate category/feed (fixture parity.xml, A newest),
refresh, verify 4 unread via API before arm (gate)."""
import os, sys, time, base64
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12305, "com.capyreader.app"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
_c = None

def client():
    global _c
    if _c:
        return _c
    c = Client(BASE); wait_health(c, "/healthcheck", want=(200,))
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{USER}:{PASS}".encode()).decode()
    _c = c
    return c


def _form_fields(html):
    """Parse first form: action + {name: value} for inputs (names only
    are ever printed; values stay in memory)."""
    import re as _re
    m = _re.search(r'<form[^>]*action="([^"]*)"', html)
    action = m.group(1) if m else ""
    fields = {}
    for tag in _re.findall(r"<input[^>]*>", html):
        nm = _re.search(r'name="([^"]+)"', tag)
        if not nm:
            continue
        if 'type="checkbox"' in tag and "checked" not in tag:
            continue
        vm = _re.search(r'value="([^"]*)"', tag)
        fields[nm.group(1)] = vm.group(1) if vm else ""
    return action, fields

def _quiet_post(c, path, form):
    """POST form without printing the body (ClientLogin returns Auth=)."""
    import urllib.request, urllib.parse, urllib.error
    data = urllib.parse.urlencode(form).encode()
    req = urllib.request.Request(c.base + path, method="POST", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with c.opener.open(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")

def enable_google_reader():
    # 51294174980: Capy Reader-API login 401. Miniflux Google Reader
    # integration is OFF by default with separate credentials; enable
    # it for the made-up user via the web integrations form (field
    # names parsed from the page, not guessed), then verify ClientLogin.
    c = Client(BASE); wait_health(c, "/healthcheck", want=(200,))
    code, html = c.req("GET", "/")
    action, fields = _form_fields(html)
    for k in list(fields):
        if "user" in k.lower():
            fields[k] = USER
        elif "pass" in k.lower():
            fields[k] = PASS
    code, _ = _quiet_post(c, action or "/login", fields)
    print("miniflux web login", code, "fields", sorted(fields), flush=True)
    code, html = c.req("GET", "/settings/integrations")
    action, fields = _form_fields(html)
    gr = [k for k in fields if "google" in k.lower()]
    print("integrations form", code, "action", action,
          "google fields", gr, flush=True)
    if not gr:
        # unchecked checkbox inputs were skipped above; rescan raw names
        import re as _re
        names = _re.findall(r'<input[^>]*name="([^"]*google[^"]*)"', html, _re.I)
        print("google input names (raw)", names, flush=True)
        gr = names
    for k in gr:
        lk = k.lower()
        if "enabl" in lk:
            fields[k] = "1"
        elif "user" in lk:
            fields[k] = USER
        elif "pass" in lk:
            fields[k] = PASS
    if gr:
        code, _ = _quiet_post(c, action or "/integration/update", fields)
        print("integrations update", code, flush=True)
    code, body = _quiet_post(c, "/accounts/ClientLogin",
                             {"Email": USER, "Passwd": PASS})
    print("google reader ClientLogin", code, "Auth=" in body, flush=True)
    if code != 200 or "Auth=" not in body:
        raise RuntimeError("seed gate: Miniflux Google Reader integration "
                           "not enabled/verified (51294174980 Capy 401); "
                           "do not launch app into Reader login failure")

def seed():
    enable_google_reader()
    c = client()
    code, feeds = c.json("GET", "/v1/feeds")
    for f in feeds if isinstance(feeds, list) else []:
        if "feed-fixture" in str(f.get("feed_url", "")):
            c.json("DELETE", f"/v1/feeds/{f['id']}")
    code, cats = c.json("GET", "/v1/categories")
    cat_id = None
    for cat in cats if isinstance(cats, list) else []:
        if cat.get("title") == "Parity":
            cat_id = cat["id"]
    if not cat_id:
        code, d = c.json("POST", "/v1/categories", {"title": "Parity"})
        cat_id = d.get("id") if isinstance(d, dict) else None
    code, d = c.json("POST", "/v1/feeds",
                     {"feed_url": "http://feed-fixture/parity.xml",
                      "category_id": cat_id})
    print("feed create", code, str(d)[:500], flush=True)
    fid = d.get("feed_id") or d.get("id") if isinstance(d, dict) else None
    if fid:
        c.json("PUT", f"/v1/feeds/{fid}/refresh")
    time.sleep(3)
    before = get()
    if before["unread"] != ["Parity A", "Parity B", "Parity C", "Parity D"]:
        raise RuntimeError(f"seed gate: unread={before} != A-D all unread "
                           "(private feed fetch / fixture order; explore-lock)")
    return before

def get():
    c = client()
    code, d = c.json("GET", "/v1/entries?status=unread&limit=100")
    rows = (d.get("entries") or []) if isinstance(d, dict) else []
    unread = sorted(r.get("title") for r in rows
                    if str(r.get("title", "")).startswith("Parity "))
    print("unread", unread, flush=True)
    return {"unread": unread}

def do_task(tag, second=False):
    # 1 drawer, 2 category, 3 feed, 4 Unread (gate: must genuinely occur)
    if not try_tap(["drawer", "menu", "navigation"], ["Open navigation drawer", "Menu"],
                   tag + "-drawer"):
        swipe("right", tag + "-drawer-swipe")
    time.sleep(2); r = dump(tag + "-drawer-open"); print("DRAWER", texts(r), flush=True)
    tap_any([], ["Parity"], tag + "-category")
    time.sleep(2); dump(tag + "-category-open")
    tap_any([], ["Parity Feed", "Parity"], tag + "-feed")
    time.sleep(3); r = dump(tag + "-feed-open"); print("FEED", texts(r), flush=True)
    tap_any([], ["Unread"], tag + "-unread-filter")
    time.sleep(2); r = dump(tag + "-unread"); print("UNREAD LIST order", texts(r), flush=True)
    # 5 tap A, 6-10 swipe B,C,back B,C,D (reporter sequence)
    tap_any([], ["Parity A"], tag + "-article-a")
    time.sleep(2); dump(tag + "-article-a-open")
    seq = [("left", "b"), ("left", "c"), ("right", "b-review"),
           ("left", "c-review"), ("left", "d")]
    if second:  # alt route: same re-view via back/forward buttons if present
        seq = [("left", "b"), ("left", "c"), ("right", "b-review"),
               ("left", "c-review"), ("left", "d")]
    for direction, name in seq:
        swipe(direction, tag + f"-swipe-{name}")
    back(); time.sleep(2); dump(tag + "-before-save")  # before refresh/sync
    swipe("down", tag + "-refresh")  # 12 pull-to-refresh (BUG STEP sync)
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag); setup_server_login(tag, APP_URL)
    time.sleep(3); r = dump(tag + "-ready"); print("READY UI", texts(r), flush=True)
    flat = " ".join((n.get("text") or "") for n in nodes(r))
    if "401" in flat or "Failed with status" in flat:
        raise RuntimeError(f"setup gate: Capy login failed, not tapping drawer/category on login screen ui={texts(r)}")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
