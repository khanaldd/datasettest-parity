#!/usr/bin/env python3
"""kashcal-363 website: duplicate keeps CATEGORIES (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal363 import seed, get, BASE, CAL, TITLE, TAG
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
    pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
    if MODE != "explore":
        click_any(pg, ["button:has-text('New event')",
                       "[aria-label*='new event' i]"], "new-event")
        pg.wait_for_timeout(3000); dump_dom(pg, "event-form")
        fill_by_label(pg, "title", TITLE, "title")
        for pat, val in [("location", "Harbour office"),
                         ("description|note", "Tagged event note"),
                         ("categor|tag", TAG)]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled")
        select_by_option(pg, CAL, "cal")
        dump_dom(pg, "before-save-create")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"],
                  "save-create")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save-create")
        click_any(pg, [f"text={TITLE}"], "open-event")
        pg.wait_for_timeout(3000); dump_dom(pg, "event")
        dump_dom(pg, "before-save")
        if not try_click(pg, ["button:has-text('Duplicate')",
                              "text=Duplicate"], "duplicate"):
            try_click(pg, ["button:has-text('Edit')",
                           "[aria-label*='edit' i]"], "edit")
            pg.wait_for_timeout(3000); dump_dom(pg, "edit-form")
            click_any(pg, ["button:has-text('Duplicate')",
                           "text=Duplicate"], "duplicate2")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-duplicate")
        dump_dom(pg, "before-save-copy")
        try_click(pg, ["button:has-text('Save')", "button[type=submit]"],
                  "save-copy")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
