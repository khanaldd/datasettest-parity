#!/usr/bin/env python3
"""nextcloud-notes-935 website: Notes web create note body This is a note,
rename/title Foo Bar, autosave. Right title Foo Bar. Website-first kill-check."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudnotes935 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/notes/"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss", e, flush=True)
    dismiss_nc_wizard(pg)
    pg.goto(WEB, wait_until="networkidle", timeout=90000); pg.wait_for_timeout(4000)
    dump_dom(pg, "notes-home")
    print("BODY", pg.inner_text("body")[:2000], flush=True)
    if MODE != "explore":
        try_click(pg, ["button[aria-label='Dismiss']"], "dismiss")
        pg.wait_for_timeout(1000)
        try:
            pg.get_by_text("New note", exact=True).first.click(force=True, timeout=8000)
            print("clicked New note force", flush=True)
        except Exception as e:
            print("new note force miss", e, flush=True)
            pg.evaluate("() => { const els=[...document.querySelectorAll('button,a')]; const el=els.find(e=>e.textContent.trim()==='New note'); if(el) el.click(); }")
        pg.wait_for_timeout(2500); dump_dom(pg, "editor")
        print("EDITOR BODY", pg.inner_text("body")[:2000], flush=True)
        # type body into Nextcloud Text editor
        info = pg.evaluate("""() => [...document.querySelectorAll('textarea,[contenteditable],input')]
          .filter(e=>e.offsetParent!==null).map(e=>({tag:e.tagName,cls:e.className,id:e.id,ce:e.getAttribute('contenteditable'),ph:e.placeholder||'',aria:e.getAttribute('aria-label')||''}))""")
        print("EDITABLES", info, flush=True)
        typed=False
        for sel in [".tiptap", "[contenteditable='true']", "div[role='textbox']", "main [contenteditable]"]:
            loc=pg.locator(sel)
            for i in range(loc.count()):
                try:
                    if loc.nth(i).is_visible():
                        loc.nth(i).click(); pg.wait_for_timeout(800)
                        pg.keyboard.type("This is a note\nParity body."); typed=True; break
                except Exception as e: print("type miss",sel,e,flush=True)
            if typed: break
        print("typed body",typed,flush=True)
        pg.wait_for_timeout(3000)
        if "This is a note" not in pg.inner_text("body"):
            print("body not in page, retry insert_text", flush=True)
            try:
                pg.locator(".tiptap").first.click(); pg.wait_for_timeout(800)
                pg.keyboard.insert_text("This is a note\nParity body.")
            except Exception as e: print("insert retry miss", e, flush=True)
            pg.wait_for_timeout(3000)
        print("body in page", "This is a note" in pg.inner_text("body"), flush=True)
        pg.wait_for_timeout(5000); dump_dom(pg, "after-body")
        print("AFTER BODY TEXT", pg.inner_text("body")[:1500], flush=True)
        # rename via Files web (title = filename in Notes)
        renamed=False
        pg.goto(f"http://127.0.0.1:{PORT}/apps/files/?dir=/Notes", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(5000); dump_dom(pg,"files-notes")
        print("FILES BODY", pg.inner_text("body")[:1500], flush=True)
        # open actions for the .md file row
        try:
            row = pg.locator("tr, [role='row']").filter(has_text=".md").first
            row.hover(); pg.wait_for_timeout(1000)
            btns = row.locator("button")
            print("row buttons", btns.count(), flush=True)
            for i in range(btns.count()):
                try:
                    aria = btns.nth(i).get_attribute("aria-label") or ""
                    print("row btn", i, aria, flush=True)
                    if "action" in aria.lower() or "more" in aria.lower():
                        btns.nth(i).click(); break
                except Exception: pass
        except Exception as e: print("files row miss", e, flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg,"files-actions")
        print("FILES ACTIONS BODY", pg.inner_text("body")[:1500], flush=True)
        if try_click(pg, ["text=Rename", "button:has-text('Rename')"], "rename"):
            pg.wait_for_timeout(1500); dump_dom(pg,"rename-form")
            loc=pg.locator("input[type='text'], input:not([type])")
            for i in range(loc.count()):
                try:
                    if loc.nth(i).is_visible() and ".md" in (loc.nth(i).input_value() or "x"):
                        loc.nth(i).click(); pg.keyboard.press("Control+A"); pg.keyboard.type("Foo Bar.md"); renamed=True; break
                except Exception: pass
            if not renamed:
                for i in range(loc.count()):
                    try:
                        if loc.nth(i).is_visible():
                            loc.nth(i).click(); pg.keyboard.press("Control+A"); pg.keyboard.type("Foo Bar.md"); renamed=True; break
                    except Exception: pass
            pg.keyboard.press("Enter"); pg.wait_for_timeout(2000)
            try_click(pg,["button:has-text('Rename')","button:has-text('Save')","button:has-text('OK')"],"rename-confirm")
        print("renamed",renamed,flush=True)
        dump_dom(pg, "before-save"); pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
