#!/usr/bin/env python3
"""keepit-22 website: keepIT web paste same 3 lines into checklist. Expect 3 items. Clipboard via browser permissions gate (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_keepit22 import seed, get, BASE, TITLE, LINES, EMAIL, KPASS
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, EMAIL, KPASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["button:has-text('New')", "text=New checklist",
                       "[aria-label*='new' i]"], "new")
        pg.wait_for_timeout(2000); dump_dom(pg, "form")
        try_click(pg, ["text=Checklist", "text=List"], "type")
        try: fill_by_label(pg, "title|name", TITLE, "title")
        except Exception as e: print("fill miss", e, flush=True)
        dump_dom(pg, "before-save")
        # type the 3 lines with real newlines into first item field (paste-equivalent;
        # clipboard paste route recorded as gate in README)
        out = pg.evaluate("""(lines) => {
          const els = [...document.querySelectorAll('input,textarea,[contenteditable]')]
            .filter(e => !['hidden','checkbox','radio','submit'].includes(e.type));
          const el = els[els.length - 1];
          if (!el) return null;
          el.focus();
          document.execCommand('insertText', false, lines.join('\n'));
          return {tag: el.tagName, id: el.id}; }""", LINES)
        print("insert lines", out, flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "pasted")
        try_click(pg, ["button:has-text('Save')", "button:has-text('Done')"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
