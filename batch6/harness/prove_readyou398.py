#!/usr/bin/env python3
"""readyou-398 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 7 actions.
Bug: Mark All as Read (Fever) sends before=ms; Miniflux drops it, A/B/C stay
unread server-side. Right: all read. Seed: category Parity + feed-fixture
parity.xml (A 8d/B 2d/C 30m relative pubDates, generated here into the
compose feed dir if FEED_DIR set, else gate), Fever enabled + API key via
Miniflux API (key in memory only, never printed). Check: /v1/entries unread."""
import os, sys, time, datetime, email.utils
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12602, "me.ash.reader"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}/fever/"
TITLES = ["Parity A", "Parity B", "Parity C"]
_key = None

def client():
    c = Client(BASE); wait_health(c, "/healthcheck", want=(200,))
    return c

def admin():
    c = client()
    code, out = c.json("POST", "/v1/users",
                       {"username": USER, "password": PASS, "is_admin": True})
    print("ensure user", code, flush=True)
    # login for session, then API key + fever integration attempts (explore gates)
    c.json("POST", "/v1/login", {"username": USER, "password": PASS})
    code, me = c.json("GET", "/v1/me")
    print("me keys", list(me) if isinstance(me, dict) else me, flush=True)
    return c

def api_key(c):
    global _key
    if _key: return _key
    code, out = c.json("POST", "/v1/api-keys", {"description": "parity398"})
    print("api-key create", code, "keys", list(out) if isinstance(out, dict) else type(out),
          flush=True)
    if isinstance(out, dict):
        _key = out.get("token") or out.get("api_key") or out.get("key")
    if not _key:
        code, out = c.json("GET", "/v1/api-keys")
        print("api-keys list", code, flush=True)
        if isinstance(out, list) and out:
            _key = out[0].get("token") or out[0].get("api_key")
    if not _key:
        raise RuntimeError("SEED GATE: Miniflux API key not obtained (explore /v1/me shape)")
    return _key

def write_feed():
    feed_dir = os.environ.get("FEED_DIR", "")
    now = datetime.datetime.now(datetime.timezone.utc)
    items = ""
    for title, age in [("Parity A", datetime.timedelta(days=8)),
                       ("Parity B", datetime.timedelta(days=2)),
                       ("Parity C", datetime.timedelta(minutes=30))]:
        items += (f"<item><title>{title}</title><link>http://feed-fixture/{title[-1]}"
                  f"</link><guid>parity398-{title[-1]}</guid><pubDate>"
                  f"{email.utils.format_datetime(now - age)}</pubDate>"
                  f"<description>parity</description></item>")
    xml = ('<?xml version="1.0"?><rss version="2.0"><channel><title>Parity Feed'
           f'</title><link>http://feed-fixture/</link>{items}</channel></rss>')
    if feed_dir:
        os.makedirs(feed_dir, exist_ok=True)
        open(os.path.join(feed_dir, "parity.xml"), "w").write(xml)
        print("feed written", feed_dir, flush=True)
    else:
        print("FEED GATE: FEED_DIR unset; parity.xml must exist in compose feed/",
              flush=True)

def seed():
    write_feed(); c = admin(); key = api_key(c)
    c.headers["X-Auth-Token"] = key
    code, cats = c.json("GET", "/v1/categories")
    cat = next((x for x in cats if x.get("title") == "Parity"), None) \
        if isinstance(cats, list) else None
    if not cat:
        code, cat = c.json("POST", "/v1/categories", {"title": "Parity"})
    print("category", code, cat, flush=True)
    cat_id = cat.get("id") if isinstance(cat, dict) else None
    code, feeds = c.json("GET", "/v1/feeds")
    feed = next((x for x in feeds if "parity" in (x.get("feed_url") or "")),
                None) if isinstance(feeds, list) else None
    if not feed:
        code, feed = c.json("POST", "/v1/feeds",
                            {"feed_url": "http://feed-fixture/parity.xml",
                             "category_id": cat_id})
        print("feed create", code, feed, flush=True)
    fid = feed.get("id") if isinstance(feed, dict) else None
    if fid:
        print("feed refresh", c.json("PUT", f"/v1/feeds/{fid}/refresh")[0], flush=True)
    # reset: mark A/B/C unread via entries status update
    code, out = c.json("GET", "/v1/entries?limit=100")
    entries = out.get("entries", []) if isinstance(out, dict) else []
    ids = [e["id"] for e in entries if e.get("title") in TITLES]
    print("seed entries", [(e.get("title"), e.get("status")) for e in entries], flush=True)
    if len(ids) < 3:
        raise RuntimeError(f"SEED GATE: expected Parity A/B/C entries, got {ids} "
                           "(feed fetch/private-network gate, bug.md)")
    print("mark unread", c.json("PUT", "/v1/entries",
          {"entry_ids": ids, "status": "unread"})[0], flush=True)
    # Fever integration enable attempt (shape explore-locked)
    for path, body in [("/v1/integrations", {"fever_enabled": True,
                        "fever_username": USER, "fever_password": PASS}),
                       ("/v1/me", {"fever_enabled": True})]:
        print("fever enable", path, c.json("PUT", path, body)[0], flush=True)
    return get()

def get():
    c = client(); c.headers["X-Auth-Token"] = api_key(admin())
    code, out = c.json("GET", "/v1/entries?status=unread&limit=100")
    entries = out.get("entries", []) if isinstance(out, dict) else []
    unread = sorted(e["title"] for e in entries if e.get("title") in TITLES)
    print("unread", unread, flush=True)
    return {"unread": unread}

def do_task(tag, second=False):
    tap_any([], ["Parity"], tag + "-category"); time.sleep(2); dump(tag + "-feeds")
    tap_any([], ["Parity Feed", "Parity"], tag + "-feed"); time.sleep(2)
    dump(tag + "-articles")
    try_tap([], ["Unread"], tag + "-unread-filter"); time.sleep(1.5)
    dump(tag + "-before-save")
    if second:  # interval variant: 7d button (buggy marks all, right only A)
        tap_any([], ["Mark as read", "Mark all as read"], tag + "-mark-menu")
        time.sleep(1.5); dump(tag + "-mark-options")
        tap_any([], ["7 days", "Older than 7 days", "Mark older than a week"],
                tag + "-mark-7d")
    else:
        if not try_tap([], ["Mark All as Read", "Mark all as read"], tag + "-mark-all"):
            tap_any(["more", "overflow"], ["More options", "More"], tag + "-overflow")
            time.sleep(1.5); dump(tag + "-menu")
            tap_any([], ["Mark All as Read", "Mark all as read"], tag + "-mark-all2")
    time.sleep(3); dump(tag + "-after-save")
    adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1.5)
    swipe("down", tag + "-refresh"); time.sleep(4); dump(tag + "-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    if before["unread"] != TITLES:
        raise RuntimeError(f"seed gate: before unread {before}")
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
