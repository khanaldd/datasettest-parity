#!/usr/bin/env python3
"""nextcloud-notes-1104: dash in note title stripped on save Notes web website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudnotes1104 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/notes/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        clicked_new = try_click(pg, ["button:has-text('New note')", "#notes_new_note",
                       "[aria-label*='New note' i]", "text=New note"], "new")
        if not clicked_new:
            # NC20 Notes welcome: New note not Playwright-visible
            # (51734556607); JS-click any element labelled New note.
            info = pg.evaluate("""() => [...document.querySelectorAll('button,a,[role=button]')]
                .map(e=>({t:(e.textContent||'').trim().slice(0,60),id:e.id,cls:e.className}))""")
            print("all buttons", info, flush=True)
            print("js new-note click", pg.evaluate("""() => {
                const m=document.getElementById('notes_new_note') ||
                  [...document.querySelectorAll('button,a,[role=button]')]
                    .find(e=>(e.textContent||'').trim()==='New note');
                if(m){ m.click(); return m.tagName+' '+m.id+' '+m.className; }
                return null; }"""), flush=True)
            pg.wait_for_timeout(3000)
        pg.wait_for_timeout(2500); dump_dom(pg, "editor")
        # Notes web editor is a textarea/contenteditable, not a labelled
        # input (1104 full 51379859859: fill_by_label created empty
        # "New note.txt"). Find + click the editor, type title as first
        # line, then body; autosave on blur/wait.
        info = pg.evaluate("""() => [...document.querySelectorAll(
            'textarea,[contenteditable=true],.CodeMirror,#notes_editor div')]
            .map(e=>({tag:e.tagName,id:e.id,cls:e.className,
                      ce:e.getAttribute('contenteditable')}))""")
        print("editor candidates", info, flush=True)
        clicked = None
        for sel in [".CodeMirror-code", ".CodeMirror", "textarea",
                    "[contenteditable='true']", "#notes_editor"]:
            try:
                pg.click(sel, timeout=3000, force=True); clicked = sel; break
            except Exception as e:
                print("editor click miss", sel, str(e)[:120], flush=True)
        if not clicked:
            print("js editor focus", pg.evaluate("""() => {
                const e=document.querySelector('.CodeMirror-code') ||
                        document.querySelector('.CodeMirror');
                if(e){ e.click(); e.focus && e.focus();
                       return e.className; } return null; }"""), flush=True)
            clicked = "js-focus"
        if not clicked:
            pg.mouse.click(700, 300); clicked = "coords700,300"
        print("editor clicked", clicked, flush=True)
        pg.keyboard.press("Control+A"); pg.keyboard.press("Delete")
        pg.keyboard.type('2021-03-24 - Example note title', delay=30)
        pg.keyboard.press("Enter")
        pg.keyboard.type("Parity seed body.", delay=30)
        dump_dom(pg, "before-save")
        pg.wait_for_timeout(6000)  # autosave
        pg.mouse.click(200, 200); pg.wait_for_timeout(4000)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
