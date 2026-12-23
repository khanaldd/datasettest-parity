#!/usr/bin/env python3
"""vicu-99 website arm (LOCAL PREP ONLY, not run): Vikunja web, same task.
Due tomorrow 09:00 + at-due reminder, move +2d 10:30. Expect reminder_at_due. MODE=explore: seed+login+DOM dumps only, no save."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from prove_vicu99 import seed, get, TITLE, PORT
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
        click_any(pg, [f"text={TITLE}"], "open-task")
        pg.wait_for_timeout(2000); dump_dom(pg, "task-detail")
        # due tomorrow 09:00 + reminder at due, save, reopen, move to +2d 10:30
        d1 = datetime.date.today() + datetime.timedelta(days=1)
        d2 = datetime.date.today() + datetime.timedelta(days=2)
        for pat, val in [("due|date", d1.isoformat()), ("time", "09:00")]:
            try: fill_by_label(pg, pat, val, "due1-" + pat)
            except Exception as e: print("due fill miss", pat, e, flush=True)
        try_click(pg, ["text=Reminder", "button:has-text('Reminder')"], "reminders")
        pg.wait_for_timeout(1500); dump_dom(pg, "reminders")
        try_click(pg, ["text=At due", "text=at due time"], "reminder-at-due")
        dump_dom(pg, "before-save1")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save1")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save1")
        click_any(pg, [f"text={TITLE}"], "reopen")
        pg.wait_for_timeout(2000); dump_dom(pg, "reopened")
        for pat, val in [("due|date", d2.isoformat()), ("time", "10:30")]:
            try: fill_by_label(pg, pat, val, "due2-" + pat)
            except Exception as e: print("due2 fill miss", pat, e, flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
