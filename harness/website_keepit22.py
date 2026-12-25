#!/usr/bin/env python3
"""keepit-22 web: paste 3 lines into checklist, expect 3 items.
51733783362: Create-list aria button + evaluate syntax fix."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_keepit22 import seed, get, BASE, TITLE, LINES, EMAIL, KPASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(viewport={"width": 1280, "height": 900},
                        permissions=["clipboard-read", "clipboard-write"])
    pg = ctx.new_page()
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_generic(pg, EMAIL, KPASS, "web-login")
    pg.wait_for_timeout(2500); dump_dom(pg, "home")
    if MODE != "explore":
        print("buttons", pg.evaluate("""() => [...document.querySelectorAll('button')].map(e=>({aria:e.getAttribute('aria-label')||'',title:e.title||'',t:(e.textContent||'').trim().slice(0,40)}))"""), flush=True)
        # checklist icon at right of "Take a note..." box (51734862493 screenshot);
        # "Create list" is a sidebar label list, not a checklist note.
        if not try_click(pg, ["[aria-label*='checklist' i]", "[title*='checklist' i]",
                              "[aria-label*='New list' i]"], "new"):
            pg.mouse.click(1015, 112)
        pg.wait_for_timeout(2500); dump_dom(pg, "form")
        pass  # checklist editor opens directly
        pg.wait_for_timeout(1500); dump_dom(pg, "type-open")
        # title: first text input / placeholder Title
        print("title fill", pg.evaluate("""(title) => {
          const els=[...document.querySelectorAll('input,textarea,[contenteditable]')]
            .filter(e=>!['hidden','checkbox','radio','submit','search'].includes(e.type));
          const info=els.map(e=>({tag:e.tagName,type:e.type||'',ph:e.placeholder||'',
            aria:e.getAttribute('aria-label')||''}));
          const el=els.find(e=>/title|name/i.test((e.placeholder||'')+' '+(e.getAttribute('aria-label')||'')))||els[0];
          if(el){ el.focus(); document.execCommand('insertText',false,title); }
          return {info, filled: !!el}; }""", TITLE), flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "titled")
        try_click(pg, ["text=/add item/i", "[aria-label*='item' i]",
                       "text=/new item/i"], "add-item")
        pg.wait_for_timeout(1500); dump_dom(pg, "item-form")
        dump_dom(pg, "before-save")
        text = "\n".join(LINES)
        pg.evaluate("(t) => navigator.clipboard.writeText(t)", text)
        # focus last editable (item field), then real paste keystroke
        print("focus item", pg.evaluate("""() => {
          const els=[...document.querySelectorAll('input,textarea,[contenteditable]')]
            .filter(e=>!['hidden','checkbox','radio','submit','search'].includes(e.type));
          const el=els[els.length-1];
          if(el){ el.focus(); el.click(); }
          return els.map(e=>({tag:e.tagName,ph:e.placeholder||'',
            aria:e.getAttribute('aria-label')||''})); }"""), flush=True)
        pg.keyboard.press("Control+V")
        pg.wait_for_timeout(2500); dump_dom(pg, "pasted")
        try_click(pg, ["button:has-text('Save')", "button:has-text('Done')",
                       "[aria-label='Save']", "[aria-label='Close']"], "save")
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
