#!/usr/bin/env python3
"""tasks1407 website (LOCAL PREP ONLY, not run, NOT PROVEN). Nextcloud Tasks web duplicate Parity parent, move duplicate to List2; expect RELATED-TO kept.
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_tasks1407 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

WEB = f'http://127.0.0.1:{PORT}/apps/tasks/'
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ['text=List 1'], "step0")
        try_click(pg, ['text=Parity parent'], "step1")
        try_click(pg, ["button:has-text('Duplicate task')", 'text=Duplicate task'], "step2")
        try_click(pg, ["[aria-label*='Move' i]", 'text=Move'], "step3")
        try_click(pg, ['text=List 2'], "step4")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
