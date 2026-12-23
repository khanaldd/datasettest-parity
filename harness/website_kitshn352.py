#!/usr/bin/env python3
"""kitshn-352 website arm (LOCAL PREP ONLY, not run, NOT PROVEN).
Same task as app; expect right={'shopping_entries_exclude': ['salt', 'water']}. Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kitshn352 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB_LABELS = ['Parity Stew', 'Add to shopping', 'Add']
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    # Tandoor welcome onboarding blocks routes (51320159193).
    for _ in range(3):
        if try_click(pg, ["button:has-text('Skip')", "text=Skip"], "welcome-skip"):
            pg.wait_for_timeout(2000); dump_dom(pg, "after-skip"); break
        pg.wait_for_timeout(1000)
    if MODE != "explore":
        for n, lab in enumerate(WEB_LABELS):
            dump_dom(pg, f"step{n}-before")
            if lab in ("Save", "Confirm", "Add"): dump_dom(pg, "before-save")
            try_click(pg, [f"text={lab}", f"button:has-text('{lab}')",
                           f"[aria-label*='{lab}' i]"], f"step{n}")
            pg.wait_for_timeout(2000); dump_dom(pg, f"step{n}-after")
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
