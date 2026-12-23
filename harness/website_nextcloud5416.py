#!/usr/bin/env python3
"""nextcloud-5416 Files web create website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloud5416 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/files/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["button:has-text('New')", "[aria-label*='New' i]"], "new"); dump_dom(pg, "new-menu")
        try_click(pg, ["text=New text file", "text=New file", "text=Markdown"], "new-file"); dump_dom(pg, "name-form")
        fill_by_label(pg, "name|file", "Grüße", "name"); dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Create')", "button[type=submit]"], "create")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
