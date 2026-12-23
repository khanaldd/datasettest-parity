#!/usr/bin/env python3
"""nextcloud-notes-1104: dash in note title stripped on save Notes web website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudnotes1104 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/notes/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["button:has-text('New note')", "[aria-label*='New note' i]", "text=New note"], "new")
        pg.wait_for_timeout(2000); dump_dom(pg, "editor")
        fill_by_label(pg, "title|note|content", '2021-03-24 - Example note title', "title")
        pg.keyboard.type("\nParity seed body."); dump_dom(pg, "before-save")
        pg.wait_for_timeout(4000)  # autosave
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
