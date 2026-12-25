#!/usr/bin/env python3
"""readyou-562 website arm: FreshRSS web, mark articles older than
one day as read. Expect A read, B read, C unread."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_readyou562 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss", e, flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Parity Feed", "a:has-text('Parity Feed')",
                       "text=Parity"], "feed")
        pg.wait_for_timeout(3000); dump_dom(pg, "feed")
        # Mark-as-read dropdown (FreshRSS: #mark-read / dropdown menu)
        try_click(pg, ["#mark-read", "[id*=mark-read]",
                       "a:has-text('Mark as read')",
                       "button:has-text('Mark as read')",
                       "[title*='Mark as read' i]"], "mark-menu")
        pg.wait_for_timeout(2000); dump_dom(pg, "mark-menu")
        dump_dom(pg, "before-save")
        click_any(pg, [
            "text=Mark articles older than one day as read",
            "text=older than one day",
            "a:has-text('older than one day')",
            "text=Mark older than one day",
            "[href*='mark'][href*='day']"], "older-than-day")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(3000)
        dump_dom(pg, "refreshed")
    b.close()
after = get(); write_result(before, after)
