#!/usr/bin/env python3
"""kashcal-292 website: NC Calendar, create Room 1 in Parity292A, then edit move to Parity292B + retitle Room 2 + note in one save. Expect cal2 Room 2/edited note (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal292 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/calendar/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "calendar")
    if MODE != "explore":
        click_any(pg, ["button:has-text('New event')", "[aria-label*='new event' i]"], "new-event")
        pg.wait_for_timeout(2500); dump_dom(pg, "event-form")
        for pat, val in [("title", "Room 1"), ("description|note", "old note")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        print("calendar select", select_by_option(pg, "Parity292A"), flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save-create")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
        click_any(pg, ["text=Room 1"], "open-event"); pg.wait_for_timeout(2000)
        dump_dom(pg, "event-detail")
        try_click(pg, ["button:has-text('Edit')", "[aria-label*='edit' i]"], "edit")
        pg.wait_for_timeout(2000); dump_dom(pg, "edit-form")
        print("calendar select2", select_by_option(pg, "Parity292B"), flush=True)
        for pat, val in [("title", "Room 2"), ("description|note", "edited note")]:
            try: fill_by_label(pg, pat, val, pat + "2")
            except Exception as e: print("fill miss", pat, e, flush=True)
        dump_dom(pg, "before-save2")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save-move")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save2")
    b.close()
after = get(); write_result(before, after)
