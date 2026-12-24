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

        def add_task(title):
            pg.mouse.click(1245, 75); pg.wait_for_timeout(1500)
            fill_by_label(pg, "add.*task|new task|title", title, "new-task")
            pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
            pg.mouse.click(1168, 75); pg.wait_for_timeout(3000)
            dump_dom(pg, "task-added")

        def open_task(title, nth=0):
            loc = pg.get_by_text(title, exact=True)
            loc.nth(nth).click(); pg.wait_for_timeout(2500)
            dump_dom(pg, "task")
            print("BODY task", title, pg.inner_text("body")[:2000],
                  flush=True)

        def set_notes(desc):
            try_click(pg, ["text=Notes"], "notes-tab")
            try_click(pg, ["text=Click here to add a note."], "note-add")
            try_click(pg, ["text=Child description"], "note-existing")
            pg.wait_for_timeout(1500); dump_dom(pg, "notes")
            print("BODY notes", pg.inner_text("body")[-1200:], flush=True)
            for sel in ["textarea", "[contenteditable='true']"]:
                try:
                    el = pg.locator(sel).last
                    el.click(); pg.keyboard.press("Control+A")
                    pg.keyboard.type(desc); pg.wait_for_timeout(1000)
                    pg.mouse.click(500, 400); pg.wait_for_timeout(2000)
                    return True
                except Exception as e:
                    print("notes fill miss", sel, e, flush=True)
            return False

        def detail_menu(tag):
            pg.mouse.click(1215, 75); pg.wait_for_timeout(2000)
            dump_dom(pg, tag)
            print("BODY menu", tag, pg.inner_text("body")[-1500:],
                  flush=True)

        # parent
        add_task(PARENT); open_task(PARENT); set_notes("Umbrella description")
        detail_menu("parent-menu")
        # child as subtask if menu offers it, else top-level add
        made_child = False
        if try_click(pg, ["text=Add subtask", "text=Add sub-task",
                          "text=New subtask"], "add-subtask"):
            pg.wait_for_timeout(2000); dump_dom(pg, "subtask-form")
            print("BODY subtask", pg.inner_text("body")[-1200:], flush=True)
            try:
                fill_by_label(pg, "add.*task|new task|title|subtask",
                              CHILD, "subtask-title")
                pg.keyboard.press("Enter"); pg.wait_for_timeout(3000)
                made_child = CHILD in pg.inner_text("body")
            except Exception as e:
                print("subtask fill miss", e, flush=True)
        if not made_child:
            pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
            add_task(CHILD)
        open_task(CHILD); set_notes("Child description")
        pg.mouse.click(1245, 75); pg.wait_for_timeout(2000)
        pb0 = pg.get_by_text(PARENT, exact=True).first.bounding_box()
        pg.mouse.move(700, pb0["y"] + 17); pg.wait_for_timeout(2000)
        dump_dom(pg, "parent-row-hover")
        dump_dom(pg, "parent-row-menu")
        print("BODY parent-row-menu", pg.inner_text("body")[-800:],
              flush=True)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
        try:
            cb = pg.get_by_text(CHILD, exact=True).first.bounding_box()
            pb = pg.get_by_text(PARENT, exact=True).first.bounding_box()
            print("drag boxes", cb, pb, flush=True)
            pg.mouse.move(cb["x"] + 60, cb["y"] + cb["height"] / 2)
            pg.mouse.down(); pg.wait_for_timeout(800)
            for i in range(1, 21):
                pg.mouse.move(cb["x"] + 60 + (pb["x"] + 60 - cb["x"] - 60) * i / 20,
                              cb["y"] + (pb["y"] - cb["y"]) * i / 20)
                pg.wait_for_timeout(120)
            pg.wait_for_timeout(1000); pg.mouse.up()
            pg.wait_for_timeout(3000)
            print("BODY after-drag", pg.inner_text("body")[:1500],
                  flush=True)
        except Exception as e:
            print("drag miss", e, flush=True)
        open_task(CHILD)
        detail_menu("child-menu")
        # parent-link option in child menu?
        if try_click(pg, ["text=Set parent", "text=Add parent",
                          "text=Parent task"], "set-parent"):
            pg.wait_for_timeout(2000); dump_dom(pg, "parent-picker")
            print("BODY parent-picker", pg.inner_text("body")[-1200:],
                  flush=True)
            try_click(pg, [f"text={PARENT}"], "pick-parent")
            pg.wait_for_timeout(3000)
            open_task(CHILD); detail_menu("child-menu2")
        dump_dom(pg, "before-save")
        if not try_click(pg, ["text=Duplicate", "text=Duplicate task",
                              "text=Copy task"], "duplicate"):
            raise RuntimeError("website gate: no duplicate-task route "
                               "in NC Tasks web (pack blocker)")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-duplicate")
        print("BODY after-dup", pg.inner_text("body")[:2000], flush=True)
        # open copy: second CHILD row if present, else current detail
        try:
            open_task(CHILD, nth=1)
        except Exception as e:
            print("open copy nth1 miss", e, flush=True)
        set_notes(COPY_DESC)
        dump_dom(pg, "before-save-copy")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
