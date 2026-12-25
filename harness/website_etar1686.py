#!/usr/bin/env python3
"""etar-1686 website kill-check: NC Calendar web edit yearly all-day
event in Personal + save; preserved = still in Personal. (Web has no
offline calendar; shape labelled in case.json.)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_etar1686 import seed_web, get_web, BASE, TITLE, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import close_wizard, editor_dump, click_button, close_toasts
from playwright.sync_api import sync_playwright

before = seed_web(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/calendar/dayGridMonth/2026-08-20",
            wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
    close_wizard(pg); dump_dom(pg, "calendar2")
    if MODE != "explore":
        # navigate to Aug 2026 event via search if present, else date nav
        try:
            pg.fill("input[placeholder*='Search' i]", TITLE, timeout=5000)
            pg.wait_for_timeout(3000); dump_dom(pg, "search")
        except Exception as e:
            print("search miss", e, flush=True)
        close_toasts(pg)
        clicked = pg.evaluate("""(t) => { const e = [...document
          .querySelectorAll('a,div,span')]
          .filter(x => (x.innerText||'').trim() === t)
          .sort((a,b) => a.innerText.length - b.innerText.length)[0];
          if (e) { e.click(); return e.tagName + ':' + e.className; }
          return null; }""", TITLE)
        print("event evaluate click", clicked, flush=True)
        pg.wait_for_timeout(2000)
        print("BODYTAIL", pg.evaluate(
            "() => document.body.innerText.slice(-1800)"), flush=True)
        try:
            pg.dblclick(f"text={TITLE}", timeout=5000)
            print("dblclicked event", flush=True)
        except Exception as e:
            print("dblclick miss", e, flush=True)
        pg.wait_for_timeout(3000); editor_dump(pg, "event-open")
        try_click(pg, ["button:has-text('Edit')",
                       "[aria-label*='Edit' i]"], "edit")
        pg.wait_for_timeout(3000); editor_dump(pg, "editor")
        # recurring scope dialog if shown
        try_click(pg, ["button:has-text('All events')",
                       "button:has-text('This and all future')",
                       "button:has-text('Update')"], "scope")
        pg.wait_for_timeout(2000); editor_dump(pg, "before-save")
        btns = pg.evaluate("""() => [...document.querySelectorAll(
          'button')].map(e => (e.innerText||e.getAttribute('aria-label')
          ||'').trim()).filter(Boolean)""")
        print("BUTTONS", btns, flush=True)
        saved = pg.evaluate("""() => { const e = [...document
          .querySelectorAll('button')]
          .filter(x => ['Save','Update','Done','Update this and all future'].includes(
            (x.innerText||'').trim()))
          .sort((a,b) => b.getBoundingClientRect().x -
                         a.getBoundingClientRect().x)[0];
          if (e) { e.click(); return e.innerText; } return null; }""")
        print("save evaluate click", saved, flush=True)
        if not saved:
            # popover again: More details opens full editor
            try_click(pg, ["button:has-text('More details')"],
                      "more-details")
            pg.wait_for_timeout(3000); editor_dump(pg, "more")
            btns = pg.evaluate("""() => [...document.querySelectorAll(
              'button')].map(e => (e.innerText||
              e.getAttribute('aria-label')||'').trim()).filter(Boolean)""")
            print("BUTTONS2", btns, flush=True)
            saved = pg.evaluate("""() => { const e = [...document
              .querySelectorAll('button')]
              .filter(x => ['Save','Update','Done','Update this and all future'].includes(
                (x.innerText||'').trim()))
              .sort((a,b) => b.getBoundingClientRect().x -
                             a.getBoundingClientRect().x)[0];
              if (e) { e.click(); return e.innerText; } return null; }""")
            print("save2 evaluate click", saved, flush=True)
        if not saved:
            click_button(pg, ["Save", "Update"], "save")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get_web(); write_result(before, after)
