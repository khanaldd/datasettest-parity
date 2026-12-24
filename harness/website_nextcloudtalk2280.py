#!/usr/bin/env python3
"""talk-2280 website: same-name upload auto-renames, A preserved."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudtalk2280 import seed, get, BASE, PNG_A, PNG_B, fixture
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/spreed/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    for _ in range(4):  # first-run modal (51484005396)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(700)
        pg.mouse.click(1255, 20); pg.wait_for_timeout(700)
    dump_dom(pg, "spreed")
    if MODE != "explore":
        # seeded room exists; open it
        pg.get_by_text("Timetable Parity2280").first.click(timeout=15000)
        pg.wait_for_timeout(3000); dump_dom(pg, "room")
        for label, msg, data in [("first", "Monday timetable", PNG_A),
                                 ("second", "Tuesday timetable", PNG_B)]:
            box = pg.locator("div[contenteditable='true']").last
            box.click(); pg.keyboard.type(msg); pg.keyboard.press("Enter")
            pg.wait_for_timeout(2500); dump_dom(pg, "sent-" + label)
            # attach via file input (may need attach button first)
            if pg.locator("input[type=file]").count() == 0:
                try_click(pg, ["[aria-label*='attach' i]",
                               "[aria-label*='upload' i]",
                               "[aria-label*='add' i]"], "attach-" + label)
                pg.wait_for_timeout(1500); dump_dom(pg, "attach-menu-" + label)
            pg.locator("input[type=file]").first.set_input_files(fixture(data))
            pg.wait_for_timeout(2500); dump_dom(pg, "before-save-" + label)
            try_click(pg, ["button:has-text('Upload')",
                           "button:has-text('Send')",
                           "button:has-text('Confirm')",
                           "button:has-text('Yes')"], "upload-" + label)
            pg.wait_for_timeout(6000); dump_dom(pg, "after-save-" + label)
    b.close()
after = get(); write_result(before, after)
