#!/usr/bin/env python3
"""talk-4248 website: custom reminder target+10d 16:48 (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudtalk4248 import seed, get, BASE, ROOM, MSG, target_wrong
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})

    target, wrong = target_wrong()
    print("website target", target, "wrong", wrong, flush=True)
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/spreed/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "spreed")
    for _ in range(4):
        if try_click(pg, ["button:text-is('Skip')", "[aria-label='Close']"], "firstrun-skip"):
            pg.wait_for_timeout(1500); dump_dom(pg, "spreed-after-skip"); continue
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1200)
        dump_dom(pg, "spreed-after-esc")
        if pg.locator("text=Nextcloud on all your devices").count():
            pg.mouse.click(923, 175); pg.wait_for_timeout(1500)
            dump_dom(pg, "spreed-after-x"); continue
        break
    if MODE != "explore":
        click_any(pg, [f"text={ROOM}"], "room"); pg.wait_for_timeout(4000); dump_dom(pg, "room")
        pg.locator("div[contenteditable='true']").last.click(timeout=8000)
        pg.keyboard.type(MSG)
        dump_dom(pg, "before-save-message")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-message")
        pg.hover(f"text={MSG}"); pg.wait_for_timeout(1000); dump_dom(pg, "hover")
        pg.mouse.move(870, 300); pg.wait_for_timeout(1000); dump_dom(pg, "hover2")
        # message action buttons only (filter button also matches actions)
        pg.evaluate("""()=>{const bs=[...document.querySelectorAll('button')].filter(b=>/action|more/i.test(b.getAttribute('aria-label')||'')&&b.getBoundingClientRect().x>400); if(bs.length) bs[bs.length-1].click();}""")
        pg.wait_for_timeout(1500); dump_dom(pg, "actions")
        pg.hover("text=Set reminder"); pg.wait_for_timeout(1500)
        try_click(pg, ["text=Set reminder"], "remind")
        pg.wait_for_timeout(2000); dump_dom(pg, "remind-menu")
        click_any(pg, ["text=Custom", "text=Pick a date", "text=Choose"], "custom")
        pg.wait_for_timeout(2000); dump_dom(pg, "custom-form")
        for pat, val in [("date", target.strftime("%Y-%m-%d")), ("time", "16:48")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Set reminder')", "button:has-text('Save')",
                       "button:has-text('Confirm')", "button[type=submit]"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
