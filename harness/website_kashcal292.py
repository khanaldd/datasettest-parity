#!/usr/bin/env python3
"""kashcal-292 website: cal2 + Room 2 (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal292 import seed, get, BASE, CALS
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/calendar/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
    try_click(pg, ["[aria-label='Close']"], "first-run-close")
    pg.wait_for_timeout(2000); dump_dom(pg, "calendar2")
    if MODE != "explore":
        pg.evaluate("""() => { const el=document.querySelector(
          "[aria-label='Create new event']"); if (el) el.click(); }""")
        pg.wait_for_timeout(2000); dump_dom(pg, "new-event-clicked")
        pg.wait_for_timeout(3000); dump_dom(pg, "event-form")
        fill_by_label(pg, "title", "Room 1", "title")
        try: fill_by_label(pg, "description|note", "Old note 292", "note")
        except Exception as e: print("note miss", e, flush=True)
        pg.evaluate("""(cal) => {
          const els=[...document.querySelectorAll('*')];
          const sel=els.find(e=>e.children.length==0 &&
            e.textContent.trim()=='Personal');
          if (sel) sel.click(); }""", CALS[0])
        pg.wait_for_timeout(1500); dump_dom(pg, "cal-dropdown")
        try_click(pg, [f"text={CALS[0]}"], "cal1-pick")
        pg.wait_for_timeout(1000)
        dump_dom(pg, "before-save-create")
        pg.evaluate("""() => { const els=[...document.querySelectorAll('button')];
          const el=els.find(e=>['Save','Create'].includes(e.textContent.trim()));
          if (el) el.click(); }""")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save-create")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(4000)
        try_click(pg, ["[aria-label='Close']"], "wizard-close2")
        pg.wait_for_timeout(2000); dump_dom(pg, "after-reload")
        pg.evaluate("""() => { const els=[...document.querySelectorAll('*')];
          const el=els.find(e=>e.textContent.trim()=='Room 1');
          if (el) el.click(); }""")
        pg.wait_for_timeout(3000); dump_dom(pg, "event")
        pg.evaluate("""() => { const els=[...document.querySelectorAll('button,a')];
          const el=els.find(e=>/edit/i.test(e.getAttribute('aria-label')||'')
            || e.textContent.trim()=='Edit');
          if (el) el.click(); }""")
        pg.wait_for_timeout(3000); dump_dom(pg, "edit-form")
        pg.evaluate("""() => { const el=[...document.querySelectorAll('input')]
          .find(e=>e.value=='Room 1' || /title/i.test(e.placeholder||''));
          if (el) { el.focus(); el.value='Room 2';
            el.dispatchEvent(new Event('input',{bubbles:true}));
            el.dispatchEvent(new Event('change',{bubbles:true})); } }""")
        pg.wait_for_timeout(1000); dump_dom(pg, "retitled")
        try: fill_by_label(pg, "description|note", "Edited note 292", "note2")
        except Exception as e: print("note2 miss", e, flush=True)
        pg.evaluate("""() => {
          const els=[...document.querySelectorAll('*')];
          const sel=els.find(e=>e.children.length==0 &&
            ['Personal','parity292-cal1'].includes(e.textContent.trim()));
          if (sel) sel.click(); }""")
        pg.wait_for_timeout(1500); dump_dom(pg, "cal2-dropdown")
        try_click(pg, [f"text={CALS[1]}"], "cal2-pick")
        pg.wait_for_timeout(1000)
        dump_dom(pg, "before-save")
        pg.evaluate("""() => { const els=[...document.querySelectorAll('button')];
          const el=els.find(e=>['Save','Update'].includes(e.textContent.trim()));
          if (el) el.click(); }""")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
