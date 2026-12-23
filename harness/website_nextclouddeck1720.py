#!/usr/bin/env python3
"""deck-1720 website: tick milk/eggs, - [x] persisted (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextclouddeck1720 import seed, get, BASE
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
        click_any(pg, ["a:text-is('Parity Board 1720')", "text='Parity Board 1720'"], "board"); pg.wait_for_timeout(3000)
        # title click = inline edit (51460708163); click card body (0/3 row)
        pg.locator("text='0/3'").first.click(timeout=8000)
        pg.wait_for_timeout(2500); dump_dom(pg, "card")
        for idx, item in enumerate(["Buy milk", "Buy eggs"]):
            # label click does not tick rich-text checkbox (51462622037)
            pg.evaluate("(i)=>{const c=document.querySelectorAll('.modal-container input[type=checkbox], .modal input[type=checkbox]'); c[i].click();}", idx)
            print("ticked checkbox", idx, item, flush=True)
            pg.wait_for_timeout(1000); dump_dom(pg, "ticked")
        try_click(pg, ["text=Add due date", "text=Due date"], "due-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "due-picker")
        try_click(pg, ["text=Choose a date"], "due-choose")
        pg.wait_for_timeout(1200); dump_dom(pg, "due-cal")
        try_click(pg, ["[aria-label*='next' i]"], "due-next")
        pg.wait_for_timeout(800)
        try_click(pg, ["button:text-is('15')", "td:text-is('15')"], "due-15")
        pg.wait_for_timeout(1000); dump_dom(pg, "due-set")
        try_click(pg, ["text=Select or create a tag", "text=Labels"], "labels-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "labels")
        if not check_by_label(pg, "parity", True, "label"):
            try_click(pg, ["text='parity'"], "label-parity")
        pg.wait_for_timeout(1000); dump_dom(pg, "label-set")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button:has-text('Done')",
                       "[aria-label*='close' i]", "button[type=submit]"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
