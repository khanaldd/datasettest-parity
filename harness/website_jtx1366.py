#!/usr/bin/env python3
"""jtx-1366 website: DTSTART stays date-only after due edit (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_jtx1366 import seed, get, BASE, COLL, TITLE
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
        try_click(pg, [f"text={COLL}"], "coll")
        pg.wait_for_timeout(3000); dump_dom(pg, "coll")
        fill_by_label(pg, "add.*task|new task|title", TITLE, "new-task")
        pg.keyboard.press("Enter"); pg.wait_for_timeout(3000)
        dump_dom(pg, "task-added")
        click_any(pg, [f"text={TITLE}"], "open-task")
        pg.wait_for_timeout(2500); dump_dom(pg, "task")
        for pat, val in [("description|note", "All-day task 1366"),
                         ("start", "2027-01-15"), ("due|date", "2027-01-16"),
                         ("categor|tag", "parity")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled")
        check_by_label(pg, "all.day|no time", True, "allday")
        dump_dom(pg, "before-save-create")
        try_click(pg, ["button:has-text('Save')",
                       "[aria-label*='close' i]"], "save-create")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-create")
        click_any(pg, [f"text={TITLE}"], "reopen")
        pg.wait_for_timeout(2500); dump_dom(pg, "reopened")
        fill_by_label(pg, "due|date", "2027-01-20", "due2")
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Save')",
                       "[aria-label*='close' i]"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
