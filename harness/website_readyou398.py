#!/usr/bin/env python3
"""readyou-398 website: mark all read, A/B/C read (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import prove_readyou398 as _p
from prove_readyou398 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.wait_for_timeout(4000); dump_dom(pg, "home")
    if MODE != "explore":
        # Direct feed page (category clicks marked C read in
        # 51734523113); Mark all as read -> Are you sure? -> yes.
        pg.goto(BASE + f"/feed/{_p._feed}/entries",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "feed")
        dump_dom(pg, "before-save")
        click_any(pg, ["a:has-text('Mark all as read')",
                       "button:has-text('Mark all as read')",
                       "text=Mark all as read"], "mark-all")
        pg.wait_for_timeout(2000); dump_dom(pg, "confirm")
        try_click(pg, ["a:has-text('yes')", "button:has-text('yes')",
                       "text=yes"], "confirm-yes")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(3000)
        dump_dom(pg, "refreshed")
    b.close()
after = get(); write_result(before, after)
