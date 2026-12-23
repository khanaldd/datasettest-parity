#!/usr/bin/env python3
"""kashcal-363 website: NC Calendar create tagged event, duplicate, save copy. Expect copy CATEGORIES preserved. Gate: advanced editor categories + duplicate affordance (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal363 import seed, get, BASE, TITLE, TAG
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
        try_click(pg, ["button:has-text('More')", "text=Advanced"], "advanced")
        pg.wait_for_timeout(1500); dump_dom(pg, "advanced-form")
        for pat, val in [("title", TITLE), ("location", "Parity Room"),
                         ("description|note", "parity note 363"),
                         ("categor|tag", TAG)]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(600)
        try_click(pg, [f"text={TAG}", "button:has-text('Add')"], "tag-add")
        print("calendar select", select_by_option(pg, "Parity363"), flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save-create")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
        click_any(pg, [f"text={TITLE}"], "open-event"); pg.wait_for_timeout(2000)
        dump_dom(pg, "event-detail")
        click_any(pg, ["button:has-text('Duplicate')", "text=Duplicate",
                       "[aria-label*='duplicate' i]"], "duplicate")
        pg.wait_for_timeout(2500); dump_dom(pg, "copy-form")
        dump_dom(pg, "before-save2")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save-copy")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save2")
    b.close()
after = get(); write_result(before, after)
