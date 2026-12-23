#!/usr/bin/env python3
"""wger-1084 website: wger web log same routine exercises for today. Expect log date today (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_wger1084 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Training", "text=Workout", "text=Routines"], "training")
        pg.wait_for_timeout(2500); dump_dom(pg, "training")
        try_click(pg, ["text=Parity Routine 1084"], "routine")
        pg.wait_for_timeout(2500); dump_dom(pg, "routine")
        dump_dom(pg, "before-save")
        # log-entry forms are explore-locked; fill first weight/reps fields
        for pat, val in [("weight", "42.5"), ("reps|repetition", "9")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        try_click(pg, ["button:has-text('Save')", "button[type=submit]"], "save-log")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
