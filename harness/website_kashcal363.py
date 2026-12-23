#!/usr/bin/env python3
"""kashcal-363 website: create tagged event in parity363 calendar,
duplicate it on NC Calendar web; right = copy keeps CATEGORIES tag.
B2 rewrite after 51379787814: wizard blocked real clicks, no
calendar pick (event landed in Personal), no tag field in popover.
Now: verified wizard close, editor-scoped calendar pick, More
details for categories, duplicate via popover/menu with dumps."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_kashcal363 import seed, get, BASE, CAL, TITLE, TAG
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import (close_wizard, editor_dump, click_text,
                       try_click_text, click_button, pick_calendar)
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
        fill_by_label(pg, "title", TITLE, "title")
        for pat, val in [("location", "Harbour office"),
                         ("description|note", "Tagged event note")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        pick_calendar(pg, "Personal", CAL, "cal")
        # Categories live in the full editor: More details.
        try:
            click_button(pg, ["More details"], "more-details")
            pg.wait_for_timeout(3000); editor_dump(pg, "full-editor")
        except Exception as e:
            print("more details miss", e, flush=True)
        # Tag input: label/placeholder categor|tag, else click the
        # Categories row text then type into focused input.
        tagged = False
        try:
            fill_by_label(pg, "categor|tag", TAG, "tag")
            pg.wait_for_timeout(1500); editor_dump(pg, "tag-typed")
            # Dropdown option row must be clicked; Enter alone left
            # it unselected and Save did nothing (51382623983).
            try_click_text(pg, TAG, "tag-option")
            pg.wait_for_timeout(1200); editor_dump(pg, "tag-picked")
            tagged = True
        except Exception as e:
            print("tag fill miss", e, flush=True)
        if not tagged:
            for label in ["Categories", "Category", "Tags"]:
                if try_click_text(pg, label, "tag-row"):
                    pg.wait_for_timeout(1000); editor_dump(pg, "tag-open")
                    pg.keyboard.type(TAG); pg.wait_for_timeout(1500)
                    editor_dump(pg, "tag-typed")
                    try_click_text(pg, TAG, "tag-option")
                    pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
                    break
        editor_dump(pg, "before-save-create")
        click_button(pg, ["Save", "Create", "Update"], "save-create")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save-create")
        print("after create get", get(), flush=True)
        close_wizard(pg, "wizard2")
        click_any(pg, [f"[aria-label^='{TITLE},']", f"text={TITLE}"],
                  "open-event")
        pg.wait_for_timeout(3000); editor_dump(pg, "event")
        dump_dom(pg, "before-save")
        # Duplicate: direct button, else overflow/actions menu first.
        done = False
        for attempt in range(3):
            if try_click_text(pg, "Duplicate", f"duplicate{attempt}"):
                done = True; break
            opened = False
            for aria in ["Actions", "More actions", "More options",
                         "Open actions menu"]:
                try:
                    click_button(pg, [aria], f"menu{attempt}")
                    opened = True; break
                except Exception:
                    continue
            if not opened:
                # Edit form may hold the Duplicate button.
                try:
                    click_button(pg, ["Edit"], f"edit{attempt}")
                except Exception as e:
                    print("edit miss", e, flush=True)
            pg.wait_for_timeout(2500); editor_dump(pg, f"menu-open{attempt}")
        if not done:
            raise RuntimeError("duplicate action not found (see EDITOR dumps)")
        pg.wait_for_timeout(4000); editor_dump(pg, "after-save-duplicate")
        print("after duplicate get", get(), flush=True)
        # Copy may open as an edit form needing Save.
        dump_dom(pg, "before-save-copy")
        try:
            click_button(pg, ["Save", "Create", "Update"], "save-copy")
            pg.wait_for_timeout(6000)
        except Exception as e:
            print("save-copy miss (copy may already exist)", e, flush=True)
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
