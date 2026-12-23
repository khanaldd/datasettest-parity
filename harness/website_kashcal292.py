#!/usr/bin/env python3
"""kashcal-292 website: create Room 1 in cal1, then edit in one save:
move to cal2 + retitle Room 2 + edit note. Right = Room 2 (in cal2).
B2 rewrite after 51379802747: wizard modal blocked real clicks and
the calendar selector click hit the sidebar toggle, so the event
landed in Personal and get() saw cal2 empty. Now: verified wizard
close, editor-scoped (x>=320) real mouse clicks, calendar pick
verified in DOM before each save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal292 import seed, get, BASE, CALS
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import close_wizard, editor_dump, click_button, pick_calendar
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/calendar/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
    close_wizard(pg)
    dump_dom(pg, "calendar2")
    if MODE != "explore":
        click_any(pg, ["[aria-label='Create new event']"], "new-event")
        pg.wait_for_timeout(3000); editor_dump(pg, "event-form")
        fill_by_label(pg, "title", "Room 1", "title")
        try: fill_by_label(pg, "description|note", "Old note 292", "note")
        except Exception as e: print("note miss", e, flush=True)
        pick_calendar(pg, "Personal", CALS[0], "cal1")
        dump_dom(pg, "before-save-create")
        click_button(pg, ["Save", "Create"], "save-create")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save-create")
        print("after create get", get(), flush=True)
        close_wizard(pg, "wizard2")
        click_any(pg, ["[aria-label^='Room 1,']", "text=Room 1"], "open-event")
        pg.wait_for_timeout(3000); editor_dump(pg, "event")
        click_button(pg, ["Edit"], "edit")
        pg.wait_for_timeout(3000); editor_dump(pg, "edit-form")
        # Popover calendar selector sits under the timezone toast and
        # its dropdown did not open (51382610832); full editor shows
        # the selector clear on the right.
        click_button(pg, ["More details"], "more-details")
        pg.wait_for_timeout(3000); editor_dump(pg, "full-editor")
        pick_calendar(pg, CALS[0], CALS[1], "cal2")
        pg.evaluate("""() => { const el=[...document.querySelectorAll('input')]
          .find(e=>e.value=='Room 1');
          if (el) { el.focus(); el.select(); } }""")
        pg.keyboard.type("Room 2")
        pg.wait_for_timeout(800)
        try: fill_by_label(pg, "description|note", "Edited note 292", "note2")
        except Exception as e: print("note2 miss", e, flush=True)
        editor_dump(pg, "before-save")
        click_button(pg, ["Save", "Update"], "save")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
