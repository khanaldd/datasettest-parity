#!/usr/bin/env python3
"""k9-954 Roundcube draft edit website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_k9954 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT+1}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Drafts"], "drafts"); pg.wait_for_timeout(3000); dump_dom(pg, "drafts")
        try_click(pg, ["text=Parity draft 954"], "draft"); pg.wait_for_timeout(2000); dump_dom(pg, "draft")
        try_click(pg, ["button:has-text('Edit')", "[title*='Edit' i]", "text=Edit"], "edit"); dump_dom(pg, "composer")
        fill_by_label(pg, "subject", "Parity draft 954 edited", "subject")
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Save')", "[title*='Save' i]"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
