#!/usr/bin/env python3
"""vicu-99 website arm (LOCAL PREP ONLY, not run): Vikunja web, same task.
Create task due tomorrow 13:05, save. Expect due_time 13:05. MODE=explore: seed+login+DOM dumps only, no save."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(__file__))
from prove_vicu99 import seed, get, TITLE, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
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
        fill_by_label(pg, "task|title|add", TITLE, "title")
        # 51437801886: Enter does not create; click + ADD.
        if not try_click(pg, ["button:has-text('ADD')", "button:has-text('Add')"], "add-task"):
            pg.keyboard.press("Enter")
        pg.wait_for_timeout(3000); dump_dom(pg, "created")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2500)
        dump_dom(pg, "reloaded")
        pg.reload(wait_until="networkidle"); pg.wait_for_timeout(2500); dump_dom(pg, "reloaded")
        click_any(pg, [f"text={TITLE}", f"a:has-text('{TITLE}')", f"button:has-text('{TITLE}')"], "open-task")
        pg.wait_for_timeout(2000); dump_dom(pg, "task-detail")
        def set_due(day_offset, hh, mm, tag):
            if not try_click(pg, ["button:has-text('SET DUE DATE')",
                                  "text=SET DUE DATE"], tag + "-open"):
                click_any(pg, ["text=Due Date",
                               "text=Click here to set a due date"],
                          tag + "-open")
            pg.wait_for_timeout(1500); dump_dom(pg, tag + "-picker")
            if day_offset == 1:
                click_any(pg, ["text=Tomorrow"], tag + "-tomorrow")
            else:
                day = (datetime.date.today()
                       + datetime.timedelta(days=day_offset)).day
                out = pg.evaluate("""(day) => {
                  const cells = [...document.querySelectorAll(
                    'td,button,div,span')]
                    .filter(e => e.textContent.trim() === String(day)
                      && e.offsetParent !== null);
                  const c = cells[cells.length - 1];
                  if (c) c.click();
                  return {n: cells.length, clicked: !!c};
                }""", day)
                print("calendar day click", day, out, flush=True)
            pg.wait_for_timeout(1000)
            loc = pg.locator("input.time-control__value")
            print("time inputs", loc.count(), flush=True)
            loc.nth(0).click(); loc.nth(0).fill(hh)
            loc.nth(1).click(); loc.nth(1).fill(mm)
            pg.keyboard.press("Tab"); pg.wait_for_timeout(800)
            dump_dom(pg, tag + "-before-confirm")
            click_any(pg, ["button:has-text('CONFIRM')", "text=CONFIRM"],
                      tag + "-confirm")
            pg.wait_for_timeout(3000); dump_dom(pg, tag + "-done")
        set_due(1, "09", "00", "due1")
        # reminder at due time. 51470473929/51471231283: SET REMINDERS
        # is in body text but Playwright click timed out (right panel
        # below fold / overflow). JS-click exact-text element instead.
        def js_click(texts, tag):
            out = pg.evaluate("""(texts) => {
              const els = [...document.querySelectorAll(
                'button,a,[role=button],li,div,span')];
              const seen = els.map(e => (e.textContent||'').trim())
                .filter(t => /remind|due/i.test(t) && t.length < 60);
              for (const want of texts) {
                const el = els.find(e =>
                  (e.textContent||'').trim().toLowerCase() ===
                  want.toLowerCase());
                if (el) { el.scrollIntoView(); el.click();
                          return {clicked: want, seen}; }
              }
              return {clicked: null, seen};
            }""", texts)
            print("js_click", tag, out, flush=True)
            pg.wait_for_timeout(2000)
            return out.get("clicked")
        dump_dom(pg, "scrolled")
        js_click(["SET REMINDERS", "SET REMINDER", "Add a reminder"],
                 "reminder-open")
        dump_dom(pg, "reminder-options")
        js_click(["At due date", "At due time", "When due",
                  "At the due date", "On due date", "Due date/time"],
                 "reminder-at-due")
        dump_dom(pg, "reminder-set")
        js_click(["CONFIRM", "Confirm", "Save", "SAVE", "Done"],
                 "reminder-confirm")
        pg.wait_for_timeout(2500); dump_dom(pg, "after-save1")
        set_due(2, "10", "30", "due2")
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
