#!/usr/bin/env python3
"""etar1904 website (LOCAL PREP ONLY, not run, NOT PROVEN). Nextcloud Calendar web create Dentist chosen date 10:00-11:00; expect chosen DTSTART.
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_etar1904 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

WEB = f'http://127.0.0.1:{PORT}/apps/calendar/'
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    dismiss_nc_wizard(pg)
    if MODE != "explore":
        try_click(pg, ["button:has-text('New event')", "[aria-label*='New event' i]"], "step0")
        try: fill_any(pg, ["input[placeholder*='Title' i]", "input[name*='title' i]"], 'Dentist', "step1")
        except Exception as e: print("fill miss", e, flush=True)
        try: fill_any(pg, ["input[type='date']", "input[name*='start' i]"], '2026-08-20', "step2")
        except Exception as e: print("fill miss", e, flush=True)
        try_click(pg, ["button:has-text('Save')"], "step3")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
