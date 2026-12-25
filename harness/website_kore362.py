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
    # 51733871655: blank page = Kodi basic-auth 401 (kodi/kodi).
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        http_credentials={"username": "kodi", "password": "kodi"})
    pg = ctx.new_page()
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "landing")
    print("landing html", pg.content()[:2000], flush=True)
    if MODE != "explore":
        # 51734930546: Chorus2 loaded, search input is #search,
        # text=Music ambiguous (2 buttons).
        pg.fill("#search", "Parity Song E"); pg.keyboard.press("Enter")
        pg.wait_for_timeout(4000); dump_dom(pg, "search-results")
        print("results html", pg.content()[-3000:], flush=True)
        try_click(pg, ['text=Parity Song E'], "step2")
        pg.wait_for_timeout(2000); dump_dom(pg, "song-open")
        if not try_click(pg, ["[aria-label*='Play' i]", "button:has-text('Play')",
                              ".play", "[title*='Play' i]"], "step3"):
            # Chorus row: click song title row itself plays/adds.
            pg.mouse.click(400, 300)
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
