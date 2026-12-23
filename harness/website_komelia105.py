#!/usr/bin/env python3
"""komelia-105 website: Komga web open Book1, read to Book2 p1 / open Book2 page1, home. Expect book2 page1 IN_PROGRESS (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_komelia105 import seed, get, BASE, SERIES
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER + "@example.com", PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Libraries", "text=Library"], "libraries")
        pg.wait_for_timeout(2000); dump_dom(pg, "libraries")
        click_any(pg, [f"text={SERIES}"], "series"); pg.wait_for_timeout(2500)
        dump_dom(pg, "series")
        click_any(pg, ["text=Parity Book 1"], "book1"); pg.wait_for_timeout(2500)
        dump_dom(pg, "book1")
        click_any(pg, ["button:has-text('Read')", "a:has-text('Read')"], "read")
        pg.wait_for_timeout(3000); dump_dom(pg, "reader")
        dump_dom(pg, "before-save")
        for i in range(2):  # p1->p2/end->book2 p1 exactly (51392257701 overshot)
            try_click(pg, ["[aria-label*='next' i]", "button:has-text('Next')"],
                      f"next{i}")
            pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(1000)
            pg.mouse.click(1100, 450); pg.wait_for_timeout(2000)
            dump_dom(pg, f"reader-next{i}")
        dump_dom(pg, "after-save")
        pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(3000); dump_dom(pg, "home")
    b.close()
after = get(); write_result(before, after)
