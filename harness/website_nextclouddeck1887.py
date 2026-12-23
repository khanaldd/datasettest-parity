#!/usr/bin/env python3
"""deck-1887 website: Deck web edit, color FF5733 kept (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextclouddeck1887 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})

    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/deck/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "deck")
    for _ in range(4):  # NC first-run modal (51449176913/51456693940)
        if try_click(pg, ["button:text-is('Skip')", "[aria-label='Close']"], "firstrun-skip"):
            pg.wait_for_timeout(1500); dump_dom(pg, "deck-after-skip"); continue
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1200)
        dump_dom(pg, "deck-after-esc")
        if pg.locator("text=Nextcloud on all your devices").count():
            pg.mouse.click(923, 175); pg.wait_for_timeout(1500)
            dump_dom(pg, "deck-after-x"); continue
        break
    if MODE != "explore":
        click_any(pg, ["a:text-is('Parity')", "text='Parity'"], "board"); pg.wait_for_timeout(3000); dump_dom(pg, "board")
        pg.locator("text='Parity colour card'").first.click(position={"x": 60, "y": 55})
        pg.wait_for_timeout(2500); dump_dom(pg, "card")
        for pat, val in [("title", "Parity colour card updated"),
                         ("description", "Updated from Parity journey")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled-"+pat)
        try_click(pg, ["text=Due date", "[aria-label*='due' i]"], "due-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "due-picker")
        try_click(pg, ["td:has-text('15')", "button:has-text('15')"], "due-15")
        try_click(pg, ["text=Labels", "[aria-label*='label' i]"], "labels-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "labels")
        check_by_label(pg, "Parity", True, "label-parity")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button:has-text('Done')",
                       "[aria-label*='close' i]", "button[type=submit]"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
