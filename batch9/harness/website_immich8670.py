#!/usr/bin/env python3
"""immich-8670 web location website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_immich8670 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, "parity@example.invalid", PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=parity-location.jpg", "img"], "photo"); pg.wait_for_timeout(3000); dump_dom(pg, "photo")
        try_click(pg, ["[aria-label*='Info' i]", "[aria-label*='Details' i]"], "info"); dump_dom(pg, "info")
        try_click(pg, ["text=Edit location", "[aria-label*='location' i]"], "edit-loc"); dump_dom(pg, "loc-form")
        fill_by_label(pg, "lat", "45.4642", "lat"); fill_by_label(pg, "lon|lng", "9.1900", "lon")
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Update')", "button:has-text('Save')", "button:has-text('Confirm')"], "update")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
