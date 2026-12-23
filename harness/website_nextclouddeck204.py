#!/usr/bin/env python3
"""nextcloud-deck-204 Deck web move website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextclouddeck204 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/deck/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Parity Deck 204"], "board"); pg.wait_for_timeout(3000); dump_dom(pg, "board")
        try_click(pg, ["text=Parity card 204"], "card"); pg.wait_for_timeout(2000); dump_dom(pg, "card")
        # web oracle: move via card menu/drag (explore-lock); duedate must stay 14:30
        try_click(pg, ["[aria-label*='Move' i]", "text=Move card", "text=Move"], "move"); dump_dom(pg, "move-menu")
        dump_dom(pg, "before-save")
        try_click(pg, ["text=Stack B"], "stack-b")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
