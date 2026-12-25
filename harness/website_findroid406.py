#!/usr/bin/env python3
"""findroid-406 website: Jellyfin web mark played; expect Played+pos0.
51733757089 /web// blank page. Fix: /web/index.html, real login waits."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_findroid406 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f'http://127.0.0.1:{PORT}/web/index.html'
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "landing")
    fill_any(pg, ["input#txtManualName", "input[name=username]",
                  "input[autocomplete=username]", "input[type=text]"],
             USER, "web-user")
    fill_any(pg, ["input#txtManualPassword", "input[type=password]"],
             PASS, "web-pass")
    dump_dom(pg, "web-login-filled")
    click_any(pg, ["button:has-text('Sign In')", "button[type=submit]",
                   ".btnSubmit"], "web-submit")
    pg.wait_for_timeout(6000); dump_dom(pg, "web-after-login")
    if MODE != "explore":
        click_any(pg, ["text=Parity Movie"], "step0-item")
        pg.wait_for_timeout(4000); dump_dom(pg, "step0-item")
        # detail page: mark played button (check icon) or ... menu
        clicked = None
        try:
            pg.locator("button[title='Mark played']:visible").last.click(timeout=5000)
            clicked = "visible-mark"; print("clicked step1-mark visible", flush=True)
        except Exception as e:
            print("mark visible miss", str(e)[:200], flush=True)
        if not clicked:
            try_click(pg, ["[title='More']", ".btnMoreCommands",
                           "button:has-text('More')"], "step1-more")
            pg.wait_for_timeout(2000); dump_dom(pg, "step1-menu")
            try_click(pg, ["text=Mark played"], "step1-mark2")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
