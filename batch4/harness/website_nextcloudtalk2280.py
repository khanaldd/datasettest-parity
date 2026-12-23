#!/usr/bin/env python3
"""talk-2280 website: same-name upload auto-renames, A preserved (LOCAL PREP ONLY, not run, NOT PROVEN)."""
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
    pg.wait_for_timeout(5000); dump_dom(pg, "spreed")
    if MODE != "explore":
        try_click(pg, ["button:has-text('New conversation')", "[aria-label*='new conversation' i]"], "new")
        pg.wait_for_timeout(2000); dump_dom(pg, "new-form")
        try: fill_by_label(pg, "name", "Timetable Parity2280", "name")
        except Exception as e: print("name miss", e, flush=True)
        try: fill_by_label(pg, "participant|search|add", "bob", "bob")
        except Exception as e: print("bob miss", e, flush=True)
        pg.wait_for_timeout(2000); try_click(pg, ["text=bob"], "bob-pick")
        dump_dom(pg, "before-save-conversation")
        click_any(pg, ["button:has-text('Create')", "button:has-text('Done')"], "create")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-conversation")
        for label, msg, data in [("first", "Monday timetable", PNG_A),
                                 ("second", "Tuesday timetable", PNG_B)]:
            fill_by_label(pg, "message|write", msg, "msg-"+label)
            click_any(pg, ["button:has-text('Send')", "[aria-label*='send' i]"], "send-"+label)
            pg.wait_for_timeout(3000); dump_dom(pg, "sent-"+label)
            try_click(pg, ["[aria-label*='attach' i]", "[aria-label*='upload' i]"], "attach-"+label)
            pg.wait_for_timeout(1500); dump_dom(pg, "attach-menu-"+label)
            pg.set_input_files("input[type=file]", fixture(data))
            pg.wait_for_timeout(2000); dump_dom(pg, "before-save-"+label)
            try_click(pg, ["button:has-text('Upload')", "button:has-text('Send')",
                           "button:has-text('Confirm')"], "upload-"+label)
            pg.wait_for_timeout(6000); dump_dom(pg, "after-save-"+label)
    b.close()
after = get(); write_result(before, after)
