#!/usr/bin/env python3
"""fluffychat3997 website (LOCAL PREP ONLY, not run, NOT PROVEN). Element Web forward same thread reply to same room; expect no m.relates_to.
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_fluffychat3997 import seed, get, PORT, WEB_PORT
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
        pg.locator('text=Parity 3997').last.click(timeout=5000); pg.wait_for_timeout(2500); dump_dom(pg, 'step0-room')
        try_click(pg, ['text=parity root 3997'], "step1")
        try_click(pg, ["[aria-label*='thread' i]", 'text=Thread'], "step2")
        try_click(pg, ["[aria-label*='options' i]", "[aria-label*='Forward' i]"], "step3")
        try_click(pg, ['text=Forward'], "step4")
        try_click(pg, ['text=Parity 3997'], "step5")
        try_click(pg, ["button:has-text('Forward')", "button:has-text('Send')"], "step6")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
