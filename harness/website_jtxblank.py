#!/usr/bin/env python3
"""jtx-blank website kill-check: NC Tasks web create titled task in
parity-dst; expect blank 0, titled_in_dst 1."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_jtxblank import seed, get, BASE, DST, TITLE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
from nc_cal_b2 import close_wizard, close_toasts

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/tasks/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(10000); dump_dom(pg, "tasks")
    pg.reload(wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(8000); dump_dom(pg, "tasks2")
    if MODE != "explore":
        print("BODY", pg.evaluate(
            "() => document.body.innerText.slice(0,2500)"), flush=True)
        clicked = pg.evaluate("""(t) => { const e = [...document
          .querySelectorAll('a,div,span,li')]
          .filter(x => (x.innerText||'').trim() === t &&
            x.getBoundingClientRect().width > 0)
          .sort((a,b) => a.innerText.length - b.innerText.length)[0];
          if (e) { const a = e.querySelector('a') || e; a.click(); return a.tagName + ':' + a.className + ':' + (a.href||''); }
          return null; }""", DST)
        print("dst evaluate click", clicked, flush=True)
        if not clicked:
            raise RuntimeError("website gate: parity-dst list not clickable")
        pg.wait_for_timeout(3000); dump_dom(pg, "dst")
        print("BODYDST", pg.evaluate(
            "() => document.body.innerText.slice(0,1200)"), flush=True)
        # add-task input in list view
        try:
            pg.click("[aria-label*='Add a task' i]", timeout=5000)
            print("clicked add-task button", flush=True)
            pg.wait_for_timeout(2000)
        except Exception as e:
            print("add-task button miss", e, flush=True)
        close_wizard(pg); close_toasts(pg)
        print("INPUTS", pg.evaluate("""() => [...document
          .querySelectorAll('input')].filter(e =>
          e.getBoundingClientRect().width > 0).map(e =>
          [e.placeholder, e.getAttribute('aria-label'), e.type])"""),
          flush=True)
        filled = False
        for sel in ["input[placeholder*='Add a task' i]",
                    "input[placeholder*='task' i]"]:
            try:
                pg.evaluate("""() => { const e = [...document
                  .querySelectorAll('input')].find(x =>
                  (x.placeholder||'').includes('Add a task'));
                  if (e) { e.scrollIntoView(); e.focus(); } }""")
                pg.keyboard.type(TITLE, delay=60)
                filled = True; break
            except Exception as e:
                print("fill miss", sel, e, flush=True)
        if not filled:
            click_any(pg, ["button:has-text('Add')",
                           "[aria-label*='Add' i]"], "add")
            pg.wait_for_timeout(2000); dump_dom(pg, "add-form")
            fill_any(pg, ["input[placeholder*='title' i]",
                          "input[placeholder*='task' i]"], TITLE, "title")
        dump_dom(pg, "before-save")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get()
for _ in range(5):
    if after["titled_in_dst"]:
        break
    time.sleep(3); after = get()
write_result(before, after)
