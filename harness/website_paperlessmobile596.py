#!/usr/bin/env python3
"""paperless-596 website: created 2026-03-26 stored (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_paperlessmobile596 import seed, get, BASE, TITLE, NEW_TITLE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})

    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/documents", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "documents")
    if MODE != "explore":
        try: fill_by_label(pg, "search", TITLE, "search")
        except Exception as e: print("search miss", e, flush=True)
        pg.keyboard.press("Enter"); pg.wait_for_timeout(4000); dump_dom(pg, "results")
        click_any(pg, [f"text={TITLE}"], "doc"); pg.wait_for_timeout(3000); dump_dom(pg, "doc")
        try_click(pg, ["button:has-text('Edit')", "a:has-text('Edit')"], "edit")
        pg.wait_for_timeout(2000); dump_dom(pg, "form")
        for pat, val in [("title", NEW_TITLE), ("created|date", "2026-03-26")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled")
        select_by_option(pg, "Harbour Cranes Ltd", "correspondent")
        select_by_option(pg, "^Invoice$", "type")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
