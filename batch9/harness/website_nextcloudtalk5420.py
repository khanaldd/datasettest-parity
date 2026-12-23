#!/usr/bin/env python3
"""nextcloud-talk-5420 Talk web mention website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloudtalk5420 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/spreed/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["button:has-text('New conversation')", "[aria-label*='New conversation' i]"], "new")
        try_click(pg, ["text=Group conversation", "text=Create group conversation"], "group")
        fill_by_label(pg, "name|conversation", "Mention Parity5420", "name")
        fill_by_label(pg, "participant|search|add", "bob", "bob-search"); pg.wait_for_timeout(2000); dump_dom(pg, "bob-results")
        try_click(pg, ["text=bob"], "pick-bob")
        dump_dom(pg, "before-save-room")
        try_click(pg, ["button:has-text('Create')", "button:has-text('Done')"], "create"); pg.wait_for_timeout(3000); dump_dom(pg, "room")
        fill_by_label(pg, "message|write", "@", "at"); pg.wait_for_timeout(2000); dump_dom(pg, "mention-suggest")
        try_click(pg, ["text=bob"], "mention-bob"); pg.wait_for_timeout(1000)
        pg.keyboard.press("Backspace"); pg.keyboard.type(" please check the timetable")
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Send')", "[aria-label*='Send' i]"], "send")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
