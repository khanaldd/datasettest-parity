#!/usr/bin/env python3
"""element1757 website (LOCAL PREP ONLY, not run, NOT PROVEN). Element Web reply 'blubb blibli <3 testo'; expect &lt;3 suffix.
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_element1757 import seed, get, PORT, WEB_PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from matrix_web_common import login_element_web
from playwright.sync_api import sync_playwright

WEB = f'http://127.0.0.1:{WEB_PORT}'
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_element_web(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        pg.locator('text=Parity 1757').last.click(timeout=5000); pg.wait_for_timeout(2500); dump_dom(pg, 'step0-room')
        try_click(pg, ['text=testo pesto'], "step1-hover")
        try_click(pg, ["[aria-label*='Reply' i]"], "step2")
        try: fill_any(pg, ["[contenteditable='true']", 'textarea'], 'blubb blibli <3 testo', "step3")
        except Exception as e: print("fill miss", e, flush=True)
        dump_dom(pg, "before-save"); pg.keyboard.press('Enter')
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
