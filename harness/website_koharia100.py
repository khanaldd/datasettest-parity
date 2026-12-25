#!/usr/bin/env python3
"""koharia-100 website arm (LOCAL PREP ONLY, not run, NOT PROVEN).
Same task as app; expect right={'book2_readProgress_page': 4}. Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_koharia100 import seed, get, BASE, EMAIL
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB_LABELS = ['Parity Series', 'Book 1', 'Read', 'Book 2']
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, EMAIL, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        for n, lab in enumerate(WEB_LABELS):
            dump_dom(pg, f"step{n}-before")
            try_click(pg, [f"text={lab}", f"button:has-text('{lab}')",
                           f"[aria-label*='{lab}' i]"], f"step{n}")
            pg.wait_for_timeout(2500); dump_dom(pg, f"step{n}-after")
            if lab == "Read":
                # page through book1 (6pp) into book2 to page 4
                dump_dom(pg, "before-save")
                for i in range(10):
                    pg.keyboard.press("ArrowRight")
                    pg.wait_for_timeout(1800); dump_dom(pg, f"reader-next{i}")
        # 51734794441: 9 arrows landed book2 page 3; need page 4.
        for extra in range(3):
            if "page=4" in pg.url:
                break
            pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(1800)
            dump_dom(pg, f"reader-extra{extra}")
        print("reader final url", pg.url, flush=True)
        pg.wait_for_timeout(3000)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
