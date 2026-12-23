#!/usr/bin/env python3
"""opentasks-923 website: NC Tasks web, create task start 19:00 completed 20:00 2026-07-15 Europe/Berlin. Expect COMPLETED 18:00Z. Gate: Tasks 0.17.0 completion-time editor (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_opentasks923 import seed, get, BASE, TITLE, DATE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "tasks")
    if MODE != "explore":
        try_click(pg, ["text=Parity923"], "list")
        pg.wait_for_timeout(2000); dump_dom(pg, "list-detail")
        click_any(pg, ["button:has-text('New task')", "[aria-label*='new task' i]",
                       "input[placeholder*='task' i]"], "new-task")
        pg.wait_for_timeout(1500); dump_dom(pg, "task-form")
        try: fill_by_label(pg, "title|name|task", TITLE, "title")
        except Exception as e: print("fill miss", e, flush=True)
        pg.keyboard.press("Enter"); pg.wait_for_timeout(2000); dump_dom(pg, "created")
        click_any(pg, [f"text={TITLE}"], "open-task"); pg.wait_for_timeout(2000)
        dump_dom(pg, "task-detail")
        for pat, val in [("start", DATE + " 19:00"),
                         ("complet|ending|end", DATE + " 20:00")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled-" + pat[:4])
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
