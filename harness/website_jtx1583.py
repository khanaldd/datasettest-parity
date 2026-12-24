#!/usr/bin/env python3
"""jtx-1583 website: duplicate keeps RELATED-TO (route gate) (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_jtx1583 import seed, get, BASE, COLL, PARENT, CHILD, COPY_DESC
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
    dismiss_nc_wizard(pg)
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    # firstrun wizard overlay still present in tasks DOM
    # (Close/Next buttons, 51488049331)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body and "What's new" not in body:
            break
        print("wizard overlay", i, flush=True)
        if not try_click(pg, ["[aria-label='Close']",
                              "button[aria-label*='close' i]"],
                         "wizard-close"):
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(2000)
    dump_dom(pg, "tasks")
    if MODE != "explore":
        click_any(pg, [f"text={COLL}"], "coll")
        pg.wait_for_timeout(3000); dump_dom(pg, "coll")
        for title, desc in [(PARENT, "Umbrella description"),
                            (CHILD, "Child description")]:
            fill_by_label(pg, "add.*task|new task|title", title, "new-task")
            pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
            # Enter alone did not submit (51505764306): click arrow
            try_click(pg, ["button[aria-label*='add' i]",
                           "button[aria-label*='submit' i]"], "add-submit")
            pg.mouse.click(1168, 75)
            pg.wait_for_timeout(3000)
            dump_dom(pg, "task-added")
            print("BODY task-added", pg.inner_text("body")[:1500],
                  flush=True)
            click_any(pg, [f"text={title}"], "open-task")
            pg.wait_for_timeout(2500); dump_dom(pg, "task")
            print("BODY task", title, pg.inner_text("body")[:2500],
                  flush=True)
            for pat, val in [("description|note", desc),
                             ("due|date", "2027-01-15"),
                             ("categor|tag", "parity")]:
                try: fill_by_label(pg, pat, val, pat)
                except Exception as e: print("fill miss", pat, e, flush=True)
                pg.wait_for_timeout(800)
            if title == CHILD:
                select_by_option(pg, PARENT, "parent")
            dump_dom(pg, "before-save-task")
            try_click(pg, ["button:has-text('Save')",
                           "[aria-label*='close' i]"], "save-task")
            pg.wait_for_timeout(4000); dump_dom(pg, "after-save-task")
        click_any(pg, [f"text={CHILD}"], "open-child")
        pg.wait_for_timeout(2500); dump_dom(pg, "child")
        dump_dom(pg, "before-save")
        # GATE: pack says web duplicate route UNVERIFIED; raise if absent
        if not try_click(pg, ["button:has-text('Duplicate')",
                              "text=Duplicate",
                              "[aria-label*='duplicate' i]"], "duplicate"):
            try_click(pg, ["[aria-label*='more' i]",
                           "[aria-label*='actions' i]"], "actions")
            pg.wait_for_timeout(1500); dump_dom(pg, "actions")
            if not try_click(pg, ["text=Duplicate"], "duplicate2"):
                raise RuntimeError("website gate: no duplicate-task route "
                                   "in NC Tasks web (pack blocker)")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-duplicate")
        fill_by_label(pg, "description|note", COPY_DESC, "copy-desc")
        try: fill_by_label(pg, "due|date", "2027-01-20", "copy-due")
        except Exception as e: print("due miss", e, flush=True)
        dump_dom(pg, "before-save-copy")
        try_click(pg, ["button:has-text('Save')",
                       "[aria-label*='close' i]"], "save-copy")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
