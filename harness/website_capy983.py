#!/usr/bin/env python3
"""capy-983 website arm (LOCAL PREP ONLY): Miniflux web, open A,B,C,B,C,D in
order, back, refresh. Expect all read. Explore: seed+login+DOM only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_capy983 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2500); login_generic(pg, USER, PASS, "web-login")
    dump_dom(pg, "home")
    if MODE != "explore":
        # 51435866116: re-view B/C are already read, so they vanish
        # from the Unread list. Capture each entry URL on first open
        # and re-open B/C by URL (same re-view task as app swipes).
        urls = {}
        for title in ["Parity A", "Parity B", "Parity C", "Parity B",
                      "Parity C", "Parity D"]:
            if title in urls:
                pg.goto(urls[title], wait_until="networkidle", timeout=90000)
                print("reopen by url", title, urls[title], flush=True)
            else:
                click_any(pg, [f"text={title}"], "open-" + title)
                pg.wait_for_timeout(2000); urls[title] = pg.url
            pg.wait_for_timeout(2000); dump_dom(pg, "article")
            pg.goto(BASE + "/unread", wait_until="networkidle", timeout=90000)
            pg.wait_for_timeout(1500); dump_dom(pg, "list")
        dump_dom(pg, "before-save")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(3000)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
