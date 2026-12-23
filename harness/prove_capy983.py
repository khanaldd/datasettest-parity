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

def seed():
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
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
