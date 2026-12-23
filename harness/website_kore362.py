#!/usr/bin/env python3
"""kore362 website (LOCAL PREP ONLY, not run, NOT PROVEN). Kodi Chorus2 play Parity Song E; expect playlist exactly [Song E].
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kore362 import seed, get, PORT, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

WEB = BASE
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, "kodi", "kodi", "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ['text=Music'], "step0")
        try: fill_any(pg, ["input[type='search']", "input[placeholder*='Search' i]"], 'Parity Song E', "step1")
        except Exception as e: print("fill miss", e, flush=True)
        try_click(pg, ['text=Parity Song E'], "step2")
        try_click(pg, ["[aria-label*='Play' i]", "button:has-text('Play')"], "step3")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
