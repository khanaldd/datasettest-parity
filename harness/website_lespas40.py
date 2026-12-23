#!/usr/bin/env python3
"""lespas-40 Nextcloud Files rename conflict website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lespas40 import seed, get, PORT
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
        try_click(pg, ["text=.ParityTrip"], "hidden-folder")
        try_click(pg, ["[aria-label*='Actions' i]", "button:has-text('Rename')", "text=Rename"], "rename")
        fill_by_label(pg, "name|rename", "ParityTrip", "rename-to"); dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Rename')", "button:has-text('OK')", "button[type=submit]"], "rename-submit")
        pg.wait_for_timeout(2000); dump_dom(pg, "conflict")  # expect conflict, keep both; cancel if prompted
        try_click(pg, ["button:has-text('Cancel')", "button:has-text('Keep both')"], "keep-both")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
