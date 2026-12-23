#!/usr/bin/env python3
"""jellyfin565 website (LOCAL PREP ONLY, not run, NOT PROVEN). Jellyfin web play/resume fixture to 6:00 stop; expect ~360000ms.
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_jellyfin565 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

WEB = f'http://127.0.0.1:{PORT}/web/'
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ['text=Parity Movie'], "step0")
        try_click(pg, ["button:has-text('Play')", "button:has-text('Resume')"], "step1")
        pg.wait_for_timeout(8000); dump_dom(pg, "step2-wait")
        dump_dom(pg, "before-save"); pg.keyboard.press('Escape')
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
