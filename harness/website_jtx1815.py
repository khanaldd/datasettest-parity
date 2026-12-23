#!/usr/bin/env python3
"""jtx-1815 website: Tasks edit+move, CREATED preserved (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_jtx1815 import seed, get, BASE, SRC, DST
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})

    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg, "wizard-login")
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dismiss_nc_wizard(pg, "wizard-tasks")
    dump_dom(pg, "tasks")
    if MODE != "explore":
        try_click(pg, [f"text={SRC}"], "src"); pg.wait_for_timeout(3000); dump_dom(pg, "src")
        click_any(pg, ["text=Parity seed task 1815"], "task")
        pg.wait_for_timeout(2500); dump_dom(pg, "task")
        for pat, val in [("title|summary", "Parity moved task 1815"),
                         ("description|note", "Updated description 1815"),
                         ("due|date", "2027-01-15"), ("categor|tag", "parity")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled")
        select_by_option(pg, "High|^1$", "priority")
        dump_dom(pg, "before-save-edits")
        try_click(pg, ["button:has-text('Save')", "[aria-label*='close' i]"], "save-edits")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-edits")
        # move: drag task onto DST calendar (explore-lock selectors)
        dump_dom(pg, "before-save")
        try:
            pg.drag_and_drop("text=Parity moved task 1815", f"text={DST}")
        except Exception as e:
            print("drag move miss (explore-lock)", e, flush=True)
            try_click(pg, ["[aria-label*='more' i]", "[aria-label*='actions' i]"], "task-actions")
            pg.wait_for_timeout(1500); dump_dom(pg, "task-actions")
            try_click(pg, [f"text={DST}"], "move-dst")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
