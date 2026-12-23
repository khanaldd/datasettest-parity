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
        # 51447539163: due via SET DUE DATE -> picker (Tomorrow quick
        # select, hh:mm inputs, CONFIRM). No Save button for due.
        if not try_click(pg, ["button:has-text('SET DUE DATE')",
                              "text=SET DUE DATE"], "due-open"):
            click_any(pg, ["text=Due Date", "text=Click here to set a due date"],
                      "due-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "due-picker")
        click_any(pg, ["text=Tomorrow"], "due-tomorrow")
        pg.wait_for_timeout(1000)
        # 51455629909: JS value-set hour 13 rejected (saved 09:05);
        # use real keyboard fill on the time-control inputs.
        loc = pg.locator("input.time-control__value")
        print("time inputs", loc.count(),
              [loc.nth(i).input_value() for i in range(loc.count())], flush=True)
        loc.nth(0).click(); loc.nth(0).fill("13")
        loc.nth(1).click(); loc.nth(1).fill("05")
        pg.keyboard.press("Tab")
        print("time inputs after",
              [loc.nth(i).input_value() for i in range(loc.count())], flush=True)
        pg.wait_for_timeout(800); dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('CONFIRM')", "text=CONFIRM"], "due-confirm")
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
