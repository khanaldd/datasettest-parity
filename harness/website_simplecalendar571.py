#!/usr/bin/env python3
"""simplecalendar-571 website arm = kill-check, dispatch FIRST.
NC Calendar web (NC 31.0.8): create Event A in Green, Event B in
Red, open Event A for editing (calendar shows Green), save
unchanged -> Event A must stay in Green. CalDAV GET readback.
If final state != right, exit nonzero (kill-check failed).
Made-up account only."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_simplecalendar571 import seed, get, BASE, RIGHT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_cal_b2 import (close_wizard, editor_dump, click_text,
                       try_click_text, click_button, pick_calendar,
                       close_toasts)
from playwright.sync_api import sync_playwright


def create_event(pg, title, calendar, tag):
    click_any(pg, ["[aria-label='Create new event']",
                   "button:has-text('New event')",
                   "[aria-label*='New event' i]"], tag + "-new")
    pg.wait_for_timeout(3000); editor_dump(pg, tag + "-form")
    close_toasts(pg)
    try:
        fill_by_label(pg, "title", title, tag + "-title")
    except Exception as e:
        print("title fill_by_label miss", e, flush=True)
        fill_any(pg, ["input[placeholder*='title' i]",
                      "input[aria-label*='title' i]"],
                 title, tag + "-title2")
    pg.wait_for_timeout(1000); editor_dump(pg, tag + "-titled")
    # calendar selector currently shows one of Personal/Green/Red
    body = pg.evaluate("""() => [...document.querySelectorAll('*')]
      .filter(e=>e.children.length==0 &&
        ['Personal','Green','Red'].includes(e.textContent.trim()) &&
        e.getBoundingClientRect().x>=320 &&
        e.getBoundingClientRect().width>0)
      .map(e=>e.textContent.trim())""")
    print("calendar selector candidates", tag, body, flush=True)
    if calendar not in body:
        current = body[0] if body else "Personal"
        pick_calendar(pg, current, calendar, tag + "-cal")
    editor_dump(pg, tag + "-before-save")
    click_button(pg, ["Save", "Create", "Update"], tag + "-save")
    pg.wait_for_timeout(5000); dump_dom(pg, tag + "-after-save")
    print("after create", tag, get(), flush=True)


def main():
    before = seed(); print("website before", before, flush=True)
    after = None
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True)
            ctx = b.new_context(viewport={"width": 1280, "height": 900},
                                timezone_id="UTC", locale="en-US")
            pg = ctx.new_page()
            pg.set_default_timeout(45000)
            pg.set_default_navigation_timeout(90000)
            pg.goto(BASE + "/login", wait_until="networkidle",
                    timeout=90000)
            pg.wait_for_timeout(3000)
            login_generic(pg, USER, PASS, "web-login")
            pg.goto(BASE + "/apps/calendar/", wait_until="networkidle",
                    timeout=90000)
            pg.wait_for_timeout(6000); dump_dom(pg, "calendar")
            close_wizard(pg); dump_dom(pg, "calendar2")
            if MODE != "explore":
                create_event(pg, "Event A", "Green", "create-a")
                create_event(pg, "Event B", "Red", "create-b")
                state = get(); print("pre-edit state", state, flush=True)
                if state != RIGHT:
                    raise RuntimeError(
                        f"website pre-edit state {state} != {RIGHT} "
                        "(create route/calendar pick failed)")
                # open Event A in grid, edit, save unchanged
                pg.goto(BASE + "/apps/calendar/",
                        wait_until="networkidle", timeout=90000)
                pg.wait_for_timeout(5000); close_wizard(pg, "wizard2")
                dump_dom(pg, "grid")
                click_text(pg, "Event A", "open-a")
                pg.wait_for_timeout(3000); editor_dump(pg, "popover-a")
                close_toasts(pg)
                shown = pg.evaluate("""() => [...document.querySelectorAll('*')]
                  .filter(e=>e.children.length==0 &&
                    ['Personal','Green','Red'].includes(e.textContent.trim()) &&
                    e.getBoundingClientRect().x>=320 &&
                    e.getBoundingClientRect().width>0)
                  .map(e=>e.textContent.trim())""")
                print("edit-a calendar shown candidates", shown,
                      flush=True)
                # Save unchanged (popover Save/Update; if only a
                # detail popover, click Edit first then Save)
                try:
                    click_button(pg, ["Save", "Update"], "save-a")
                except Exception as e:
                    print("save-a direct miss, trying Edit first", e,
                          flush=True)
                    click_button(pg, ["Edit"], "edit-a")
                    pg.wait_for_timeout(3000)
                    editor_dump(pg, "editor-a")
                    click_button(pg, ["Save", "Update"], "save-a2")
                pg.wait_for_timeout(5000); dump_dom(pg, "after-save-a")
            b.close()
        after = get()
        for _ in range(5):
            if after == RIGHT:
                break
            time.sleep(3); after = get()
        print("website after", after, "right", RIGHT, flush=True)
    except Exception as e:
        after = get()
        print("KILL-CHECK FAILED:", e, "after", after, flush=True)
        os.makedirs(EVID, exist_ok=True)
        json.dump({"status": "KILL-CHECK FAILED", "reason": str(e),
                   "before": before, "after": after, "right": RIGHT},
                  open(f"{EVID}/kill-check.json", "w"), indent=2)
        write_result(before, after)
        sys.exit(1)
    write_result(before, after)
    if MODE != "explore":
        if after != RIGHT:
            print("KILL-CHECK FAILED final", after, flush=True)
            sys.exit(1)
        print("KILL-CHECK PASSED website stays Green", after,
              flush=True)


if __name__ == "__main__":
    main()
