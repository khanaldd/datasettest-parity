#!/usr/bin/env python3
"""kashcal-340 website arm: Nextcloud Calendar web as
organizer@example.com, same event+attendee. Expect ORGANIZER mailto.
CONT8A rewrite: verified wizard close (nc_cal_b2, as kashcal-292/363)
instead of dismiss_nc_wizard which left the modal blocking clicks
(51734324303 new-event click failed)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal340 import seed, get, BASE, ORG, TITLE, ATTENDEE
from common import PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import close_wizard, editor_dump, click_button, pick_calendar
from playwright.sync_api import sync_playwright

before = seed(web=True); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, ORG, PASS, "web-login")
    pg.goto(BASE + "/apps/calendar/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
    close_wizard(pg)
    dump_dom(pg, "calendar2")
    if MODE != "explore":
        click_any(pg, ["[aria-label='Create new event']"], "new-event")
        pg.wait_for_timeout(3000); editor_dump(pg, "event-form")
        fill_by_label(pg, "title", TITLE, "title")
        for pat, val in [("location", "Parity Room"),
                         ("description|note", "parity note 340")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800)
        try: pick_calendar(pg, "Personal", "Parity340", "parity340")
        except Exception as e: print("pick_calendar miss", e, flush=True)
        editor_dump(pg, "before-attendee")
        # popover editor has no attendee field (51738372625); full
        # editor via More details carries Attendees section
        try:
            click_button(pg, ["More details"], "more-details")
            pg.wait_for_timeout(3000); editor_dump(pg, "full-editor")
        except Exception as e:
            print("more-details miss", e, flush=True)
        print("EDITOR INPUTS", pg.evaluate("""() =>
          [...document.querySelectorAll('input,textarea')]
            .map(e => ({x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y),id:e.id,name:e.name,type:e.type,ph:e.placeholder,
              aria:e.getAttribute('aria-label'),
              label:e.labels&&e.labels[0]?e.labels[0].textContent:''}))"""),
              flush=True)
        print("EDITOR BUTTONS", pg.evaluate("""() =>
          [...document.querySelectorAll('button')]
            .filter(e => e.getBoundingClientRect().x >= 320)
            .map(e => e.textContent.trim()).filter(Boolean)"""), flush=True)
        # attendee search input in editor
        try:
            fill_by_label(pg, "attendee|invite",
                          ATTENDEE, "attendee")
        except Exception as e:
            print("attendee fill miss", e, flush=True)
            try_click(pg, ["text=Attendees", "text=Add attendees",
                           "[role=tab]:has-text('Attendees')"],
                      "attendees-open")
            pg.wait_for_timeout(2000); editor_dump(pg, "attendee-form")
            print("EDITOR INPUTS2", pg.evaluate("""() =>
              [...document.querySelectorAll('input,textarea')]
                .map(e => ({x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y),id:e.id,name:e.name,type:e.type,
                  ph:e.placeholder,aria:e.getAttribute('aria-label'),
                  label:e.labels&&e.labels[0]
                    ?e.labels[0].textContent:''}))"""), flush=True)
            fill_by_label(pg, "attendee|invite",
                          ATTENDEE, "attendee2")
        # JS fill does not trigger NcSelect search (51752505481: no
        # suggestion, event saved without attendee). Real typing into
        # the invitees search, then click suggestion or Enter.
        try:
            pg.click("#invitees-search-uid", timeout=5000)
            pg.keyboard.press("Control+a"); pg.keyboard.press("Backspace")
            pg.keyboard.type(ATTENDEE, delay=60)
            print("typed attendee into invitees search", flush=True)
        except Exception as e:
            print("invitees type miss", e, flush=True)
        pg.wait_for_timeout(3000); editor_dump(pg, "attendee-suggest")
        if not try_click(pg, [f"text={ATTENDEE}",
                              "[role=option]:has-text('attendee')",
                              "li:has-text('attendee@example.com')"],
                         "attendee-pick"):
            pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
            editor_dump(pg, "attendee-enter")
        pg.wait_for_timeout(1500); editor_dump(pg, "attendee-added")
        dump_dom(pg, "before-save")
        click_button(pg, ["Save", "Create"], "save")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
