#!/usr/bin/env python3
"""vikunja-app-29 website kill-check/arm: Vikunja web same task.
Create task, list description, save, reopen, select-all delete, save.
Expect description empty (right). MODE=explore dumps only after login."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_vikunjaapp29 import seed, get, TITLE, ITEM, PORT
from common import USER, PASS
from web_common import *  # noqa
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
        # add task input
        filled = False
        for sel in ["textarea[placeholder*='task' i]", "input[placeholder*='task' i]",
                    "textarea", "input[type=text]"]:
            try:
                pg.fill(sel, TITLE, timeout=4000); filled = True
                print("title filled", sel, flush=True); break
            except Exception as e:
                print("title fill miss", sel, str(e)[:120], flush=True)
        pg.keyboard.press("Enter"); pg.wait_for_timeout(2500); dump_dom(pg, "created")
        click_any(pg, [f"text={TITLE}"], "open-task")
        pg.wait_for_timeout(2000); dump_dom(pg, "task-detail")
        # description editor: click Description / editor area
        try_click(pg, ["text=Description", ".tiptap", "[contenteditable=true]",
                       ".ProseMirror"], "desc-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "editor")
        # bullet list toolbar if present
        try_click(pg, ["button[aria-label*='list' i]", "button[title*='list' i]"], "list-toggle")
        pg.wait_for_timeout(800)
        pg.keyboard.type(ITEM); pg.wait_for_timeout(1000); dump_dom(pg, "item-typed")
        try_click(pg, ["button:has-text('Save')"], "first-save")
        pg.wait_for_timeout(2500); dump_dom(pg, "after-first-save")
        print("website mid", get(), flush=True)
        # reopen description, select all, delete, save
        try_click(pg, ["text=Description", ".tiptap", "[contenteditable=true]",
                       ".ProseMirror"], "desc-reopen")
        pg.wait_for_timeout(1200); dump_dom(pg, "editor2")
        pg.keyboard.press("Control+a"); pg.wait_for_timeout(600)
        pg.keyboard.press("Backspace"); pg.wait_for_timeout(1000)
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Save')"], "final-save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
