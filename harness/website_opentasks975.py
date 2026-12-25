#!/usr/bin/env python3
"""opentasks-975 website: NC Tasks web create task, description with [] line.
Right: full description preserved. Website-first kill-check."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_opentasks975 import seed, get, BASE, TITLE, DESC
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright
before = seed(seed_task=False); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1600, "height": 1000})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "tasks")
    print("BODY", pg.inner_text("body")[:2000], flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Parity975"], "list"); pg.wait_for_timeout(3000)
        inp = pg.locator("input[placeholder*='Add a task' i]").first
        inp.click(); inp.fill(TITLE); pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        pg.get_by_text(TITLE, exact=True).first.click()
        pg.wait_for_timeout(3000); dump_dom(pg, "task-detail")
        print("DETAIL", pg.inner_text("body")[-2000:], flush=True)
        # description is under Notes tab in detail pane
        print("NOTES ELS", pg.evaluate("""() => [...document.querySelectorAll('button,a,[role=tab],li,div,span')]
          .filter(e=>e.textContent.trim()==='Notes')
          .map(e=>({tag:e.tagName,cls:e.className,role:e.getAttribute('role'),x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y),w:Math.round(e.getBoundingClientRect().width)}))"""), flush=True)
        try:
            pg.locator("button[role='tab']").filter(has_text="Notes").first.click(force=True, timeout=8000)
            print("clicked Notes tab force", flush=True)
        except Exception as e: print("notes tab force miss", e, flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg,"notes-tab")
        print("EDITABLES", pg.evaluate("""() => [...document.querySelectorAll('textarea,[contenteditable],input')]
          .map(e=>({tag:e.tagName,cls:e.className,vis:e.offsetParent!==null,ph:e.placeholder||'',x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y)}))"""), flush=True)
        print("NOTES TAB", pg.inner_text("body")[-1200:], flush=True)
        try_click(pg, ["text=Click here to add a note."], "add-note"); pg.wait_for_timeout(2000); dump_dom(pg,"add-note")
        done=False
        for sel in ["textarea", "[contenteditable='true']"]:
            loc=pg.locator(sel)
            for i in range(loc.count()):
                try:
                    if loc.nth(i).is_visible():
                        loc.nth(i).click(); pg.keyboard.type(DESC); done=True; break
                except Exception as e: print("desc miss",sel,e,flush=True)
            if done: break
        if not done:
            try_click(pg, ["text=Add description","text=Description","text=Add a description"], "desc-open")
            pg.wait_for_timeout(2000); dump_dom(pg,"desc-open")
            loc=pg.locator("textarea")
            for i in range(loc.count()):
                if loc.nth(i).is_visible():
                    loc.nth(i).click(); pg.keyboard.type(DESC); done=True; break
        print("desc typed",done,flush=True)
        dump_dom(pg, "before-save")
        pg.mouse.click(500, 400); pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
