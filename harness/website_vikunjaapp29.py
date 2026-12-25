#!/usr/bin/env python3
"""vikunja-app-29 website kill-check/arm: Vikunja web same task.
Create task, bullet-list description, save (gate: API has text), reopen
editor, select-all delete, save. Expect empty. Run 51735192823: editor
already open, Bullet list is button text, typing without editor focus
saved nothing (mid empty) - focus first .tiptap (description, not comment)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_vikunjaapp29 import seed, get, TITLE, ITEM, PORT
from common import USER, PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright

BASE = f"http://10.0.2.2:{PORT}"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    # compose PUBLICURL is 10.0.2.2 (emulator); map it to runner localhost
    b = p.chromium.launch(headless=True, args=["--host-resolver-rules=MAP 10.0.2.2 127.0.0.1"])
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/", wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Parity Project"], "project")
        pg.wait_for_timeout(2000); dump_dom(pg, "project")
        pg.fill("textarea[placeholder*='task' i]", TITLE, timeout=8000)
        pg.keyboard.press("Enter"); pg.wait_for_timeout(2500); dump_dom(pg, "created")
        click_any(pg, [f"text={TITLE}"], "open-task")
        pg.wait_for_timeout(2000); dump_dom(pg, "task-detail")
        # description editor is first .tiptap; comment editor is second
        pg.locator(".tiptap").first.click(timeout=8000)
        pg.wait_for_timeout(800); dump_dom(pg, "editor-focused")
        try_click(pg, ["button:has-text('Bullet list')"], "list-toggle")
        pg.wait_for_timeout(600)
        pg.locator(".tiptap").first.click(timeout=8000)
        pg.keyboard.type(ITEM, delay=60); pg.wait_for_timeout(1000); dump_dom(pg, "item-typed")
        dump_dom(pg, "before-first-save")
        click_any(pg, ["button:has-text('Save')"], "first-save")
        pg.wait_for_timeout(2500); dump_dom(pg, "after-first-save")
        mid = get(); print("website mid", mid, flush=True)
        if not mid["description_has_text"]:
            raise RuntimeError("website gate: list description not saved, kill-check invalid")
        # after save description is read-only with Edit button (51736741265)
        try_click(pg, ["button:has-text('Edit')"], "desc-edit")
        pg.wait_for_timeout(1000)
        pg.locator(".tiptap").first.click(timeout=8000)
        pg.wait_for_timeout(800); dump_dom(pg, "editor2")
        pg.keyboard.press("Control+a"); pg.wait_for_timeout(600)
        pg.keyboard.press("Backspace"); pg.wait_for_timeout(1000)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')"], "final-save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
