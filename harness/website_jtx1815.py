#!/usr/bin/env python3
"""jtx-1815 website: NC Tasks detail pane edit + collection-dropdown
move parity-src->parity-dst, CREATED preserved. 51458345308 explore:
pane shows Created 01/01/2020, collection dropdown, Notes tab, tags."""
import os, sys, time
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
        try_click(pg, [f"text={SRC}"], "src"); pg.wait_for_timeout(2500)
        click_any(pg, ["text=Parity seed task 1815"], "task")
        pg.wait_for_timeout(2500); dump_dom(pg, "task")
        # title in detail pane (top right)
        try:
            pg.mouse.click(1050, 75); pg.wait_for_timeout(1200)
            pg.keyboard.press("Control+A")
            pg.keyboard.type("Parity moved task 1815")
            pg.keyboard.press("Enter"); pg.wait_for_timeout(2000)
        except Exception as e: print("title miss", e, flush=True)
        dump_dom(pg, "title-edited")
        # description via Notes tab
        try:
            click_any(pg, ["text=Notes"], "notes-tab"); pg.wait_for_timeout(1500)
            dump_dom(pg, "notes")
            ta = pg.locator("textarea").last
            ta.click(); ta.fill("Updated description 1815")
            pg.wait_for_timeout(2000)
            click_any(pg, ["text=Details"], "details-tab"); pg.wait_for_timeout(1500)
        except Exception as e: print("notes miss", e, flush=True)
        # tags
        try:
            click_any(pg, ["text=Select tags"], "tags-open"); pg.wait_for_timeout(1500)
            dump_dom(pg, "tags-open")
            pg.keyboard.type("parity"); pg.wait_for_timeout(1500)
            dump_dom(pg, "tags-typed")
            try_click(pg, ["text=parity"], "tag-pick")
            pg.keyboard.press("Enter"); pg.wait_for_timeout(2000)
        except Exception as e: print("tags miss", e, flush=True)
        # priority
        try:
            click_any(pg, ["text=Priority 5: medium"], "prio-open")
            pg.wait_for_timeout(1500); dump_dom(pg, "prio-open")
            try_click(pg, ["text=Priority 1: high", "text=1: high",
                           "text=High"], "prio-pick")
            pg.wait_for_timeout(2000)
        except Exception as e: print("prio miss", e, flush=True)
        dump_dom(pg, "before-save-edits")
        # move via collection dropdown in pane
        dump_dom(pg, "before-save")
        pg.locator(f"text={SRC}").last.click(); pg.wait_for_timeout(2000)
        dump_dom(pg, "coll-dropdown")
        pg.locator(f"text={DST}").last.click(); pg.wait_for_timeout(5000)
        dump_dom(pg, "after-save")
    b.close()
after = get()
for i in range(6):
    if after.get("CREATED"):
        break
    time.sleep(5); after = get(); print("web poll", i, after, flush=True)
write_result(before, after)
