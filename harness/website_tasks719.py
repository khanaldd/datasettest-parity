#!/usr/bin/env python3
"""tasks-719 website: NC Tasks web complete seeded Parity percent task. Expect PERCENT-COMPLETE 100 (LOCAL PREP ONLY, not run, NOT PROVEN). Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_tasks719 import seed, get, BASE, TITLE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "tasks")
    if MODE != "explore":
        try_click(pg, ["text=Parity719"], "list")
        pg.wait_for_timeout(2000); dump_dom(pg, "list-detail")
        dump_dom(pg, "before-save")
        # complete checkbox adjacent to title (DOM dump shows exact control)
        out = pg.evaluate("""(title) => {
          const els = [...document.querySelectorAll('*')].filter(
            e => e.children.length === 0 && e.textContent.includes(title));
          if (!els.length) return null;
          let row = els[0];
          for (let i = 0; i < 6 && row; i++) {
            const cb = row.querySelector && row.querySelector(
              'input[type=checkbox],[role=checkbox],button');
            if (cb) { cb.click(); return {clicked: cb.tagName, cls: cb.className}; }
            row = row.parentElement;
          }
          return null; }""", TITLE)
        print("complete click", out, flush=True)
        if not out:
            click_any(pg, [f"text={TITLE}"], "open-task"); pg.wait_for_timeout(2000)
            dump_dom(pg, "task-detail")
            click_any(pg, ["button:has-text('Complete')",
                           "input[type=checkbox]"], "complete")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
