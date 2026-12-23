#!/usr/bin/env python3
"""kashcal-340 website arm (LOCAL PREP ONLY): Nextcloud Calendar web as
organizer@example.com, same event+attendee. Expect ORGANIZER mailto.
Gate: calendar app must be installed/enabled (seed attempts). Explore: DOM."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal340 import seed, get, BASE, ORG, TITLE, ATTENDEE
from common import PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, ORG, PASS, "web-login")
    dismiss_nc_wizard(pg, "wizard-login")
    pg.goto(BASE + "/apps/calendar/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dismiss_nc_wizard(pg, "wizard-cal")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1500)
    dump_dom(pg, "calendar")
    if MODE != "explore":
        click_any(pg, ["[aria-label='Create new event']",
                       "button:has-text('New event')",
                       "button:has-text('Event')",
                       "button:has-text('Create')"], "new-event")
        pg.wait_for_timeout(2500); dump_dom(pg, "event-form")
        for pat, val in [("title", TITLE), ("location", "Parity Room"),
                         ("description|note", "parity note 340"),
                         ("attendee|invite|email", ATTENDEE)]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled")
        try_click(pg, [f"text={ATTENDEE}", "button:has-text('Add')"], "attendee-add")
        pg.wait_for_timeout(1500); dump_dom(pg, "attendee-added")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button:has-text('Create')",
                       "button[type=submit]"], "save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
