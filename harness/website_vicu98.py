#!/usr/bin/env python3
"""vicu-98 website arm (LOCAL PREP ONLY, not run): Vikunja web, same task.
Create task due tomorrow 13:05, save. Expect due_time 13:05. MODE=explore: seed+login+DOM dumps only, no save."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from prove_vicu98 import seed, get, TITLE, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

BASE = f"http://127.0.0.1:{PORT}"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Parity Project"], "project")
        pg.wait_for_timeout(2000); dump_dom(pg, "project")
        fill_by_label(pg, "task|title|add", TITLE, "title")
        # 51437801886: Enter does not create; click + ADD.
        if not try_click(pg, ["button:has-text('ADD')", "button:has-text('Add')"], "add-task"):
            pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2500)
        dump_dom(pg, "reloaded")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2500); dump_dom(pg, "reloaded")
        click_any(pg, [f"text={TITLE}", f"a:has-text('{TITLE}')", f"button:has-text('{TITLE}')"], "open-task")
        pg.wait_for_timeout(2000); dump_dom(pg, "task-detail")
        # due tomorrow 13:05 via date/time inputs (typed if present)
        d = datetime.date.today() + datetime.timedelta(days=1)
        for pat, val in [("due|date", d.isoformat()), ("time", "13:05")]:
            try: fill_by_label(pg, pat, val, "due-" + pat)
            except Exception as e: print("due fill miss", pat, e, flush=True)
        try_click(pg, ["text=Due date", "button:has-text('Due')"], "due-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "due-picker")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
