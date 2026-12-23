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


def _forms(html):
    """All forms: [(action, {name: value}, [all input names])]."""
    import re as _re
    out = []
    for fm in _re.finditer(r"<form[^>]*>(.*?)</form>", html, _re.S | _re.I):
        tag = fm.group(0)[:fm.group(0).index(">") + 1]
        am = _re.search(r'action="([^"]*)"', tag)
        fields, names = {}, []
        for inp in _re.findall(r"<input[^>]*>", fm.group(1)):
            nm = _re.search(r'name="([^"]+)"', inp)
            if not nm:
                continue
            names.append(nm.group(1))
            if 'type="checkbox"' in inp and "checked" not in inp:
                continue
            vm = _re.search(r'value="([^"]*)"', inp)
            fields[nm.group(1)] = vm.group(1) if vm else ""
        out.append((am.group(1) if am else "", fields, names))
    return out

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

def _quiet_get(c, path):
    import urllib.request, urllib.error
    req = urllib.request.Request(c.base + path, method="GET")
    try:
        with c.opener.open(req, timeout=30) as resp:
            return resp.status, resp.read().decode("utf-8", "ignore"), resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore"), path

def enable_google_reader():
    # 51299116664: GET /settings/integrations 404 on Miniflux 2.2.6.
    # Discover the real route from settings-page links, parse ALL
    # forms (integrations page has many), fill the google-reader one.
    c = Client(BASE); wait_health(c, "/healthcheck", want=(200,))
    code, html, url = _quiet_get(c, "/")
    print("miniflux landing", code, url, flush=True)
    forms = _forms(html)
    print("landing forms", [(a, n) for a, f, n in forms], flush=True)
    for action, fields, names in forms:
        if any("user" in n.lower() for n in names):
            for k in list(fields):
                if "user" in k.lower():
                    fields[k] = USER
                elif "pass" in k.lower():
                    fields[k] = PASS
            code, _ = _quiet_post(c, action or "/login", fields)
            print("miniflux web login", code, sorted(fields), flush=True)
            break
    # route discovery
    import re as _re
    candidates = ["/integration", "/settings/integration",
                  "/settings/integrations", "/integrations"]
    for page in ("/settings", "/"):
        code, html, url = _quiet_get(c, page)
        hrefs = _re.findall(r'href="([^"]+)"', html)
        print("links on", page, code, url,
              [h for h in hrefs if "integrat" in h or "settings" in h],
              flush=True)
        for h in hrefs:
            if "integrat" in h and h not in candidates:
                candidates.insert(0, h)
    done = False
    for route in candidates:
        code, html, url = _quiet_get(c, route)
        forms = _forms(html)
        print("integrations candidate", route, code, url,
              [(a, n) for a, f, n in forms], flush=True)
        if code != 200:
            continue
        for action, fields, names in forms:
            gr = [n for n in names if "google" in n.lower()]
            if not gr:
                continue
            for k in gr:
                lk = k.lower()
                if "enabl" in lk or "activ" in lk:
                    fields[k] = "1"
                elif "user" in lk:
                    fields[k] = USER
                elif "pass" in lk:
                    fields[k] = PASS
            code, _ = _quiet_post(c, action or route, fields)
            print("integrations update", route, action, code,
                  "google fields", gr, flush=True)
            done = True
            break
        if done:
            break
    code, body = _quiet_post(c, "/accounts/ClientLogin",
                             {"Email": USER, "Passwd": PASS})
    print("google reader ClientLogin", code, "Auth=" in body, flush=True)
    if code != 200 or "Auth=" not in body:
        raise RuntimeError("seed gate: Miniflux Google Reader integration "
                           "not enabled/verified (51299116664 route 404); "
                           "see route-discovery log above")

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
    # 51304655039 screenshot: hamburger icon at (74,212), title 'All'
    # is not the drawer. Feed label in list = article row; article
    # title tap opens Chrome. Drawer first for category/feed/Unread.
    adb("shell", "input", "tap", "74", "212"); time.sleep(2)
    r = dump(tag + "-drawer-open")
    print("DRAWER", texts(r), flush=True)
    for lab, name in [("Parity", "category"), ("Parity Feed", "feed"),
                      ("Unread", "unread-filter")]:
        r = dump(tag + f"-{name}-probe")
        print("NAV PROBE", name, texts(r), flush=True)
        if exact_nodes(r, lab):
            tap_any([], [lab], tag + "-" + name)
            time.sleep(2); r = dump(tag + f"-{name}-open")
            print("NAV OPEN", name, texts(r), flush=True)
            # reopen drawer for next level if back on list
            if name != "unread-filter" and exact_nodes(r, "All"):
                adb("shell", "input", "tap", "74", "212"); time.sleep(2)
                dump(tag + f"-{name}-drawer2")
        else:
            print(f"NAV MISS {name}: {lab!r} not present (tier-A gate "
                  f"record)", flush=True)
            if exact_nodes(r, "Parity A"):
                break  # on article list; drawer levels exhausted
    r = dump(tag + "-list")
    print("LIST order", texts(r), flush=True)
    if not exact_nodes(r, "Parity A"):
        # close drawer if still open
        adb("shell", "input", "tap", "900", "1200"); time.sleep(2)
        r = dump(tag + "-list2"); print("LIST2", texts(r), flush=True)
    if not exact_nodes(r, "Parity A"):
        raise RuntimeError(f"capy list gate: Parity A not in list ui={texts(r)}")
    tap_any([], ["Parity A"], tag + "-article-a")
    time.sleep(2); r = dump(tag + "-article-a-open")
    print("ARTICLE A", texts(r), flush=True)
    if find(r, substr="Welcome to Chrome"):
        raise RuntimeError("capy article gate: opened Chrome not article")
    seq = [("left", "b"), ("left", "c"), ("right", "b-review"),
           ("left", "c-review"), ("left", "d")]
    for direction, name in seq:
        swipe(direction, tag + f"-swipe-{name}")
        time.sleep(1); r = dump(tag + f"-article-{name}")
        print("ARTICLE", name, texts(r), flush=True)
    back(); time.sleep(2); dump(tag + "-before-save")
    swipe("down", tag + "-refresh")
    time.sleep(5); dump(tag + "-after-save")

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
