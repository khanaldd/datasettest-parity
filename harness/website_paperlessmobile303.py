#!/usr/bin/env python3
"""paperless-mobile-303 website: owner retained, inbox tag removed (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_paperlessmobile303 import seed, get, BASE, TITLE, NEW_TITLE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.wait_for_timeout(4000); dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Inbox"], "inbox")
        pg.wait_for_timeout(3000); dump_dom(pg, "inbox")
        pg.mouse.click(270, 623)  # pencil edit on doc card (51471546665)
        pg.wait_for_timeout(4000); dump_dom(pg, "doc")
        for pat, val in [("title", NEW_TITLE),
                         ("correspondent", "Parity Energy"),
                         ("document.type|type", "Invoice"),
                         ("created|date", "2023-11-01")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
            pg.wait_for_timeout(800); dump_dom(pg, "filled")
        select_by_option(pg, "Parity Energy", "corr")
        select_by_option(pg, "^Invoice$", "type")
        # tags: add household, remove inbox (mark seen equivalent)
        try_click(pg, ["text=household"], "tag-household")
        pg.wait_for_timeout(1000); dump_dom(pg, "tags")
        dump_dom(pg, "before-save-edits")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"],
                  "save-edits")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save-edits")
        try_click(pg, ["text=Inbox"], "inbox2")
        pg.wait_for_timeout(3000); dump_dom(pg, "inbox2")
        pg.mouse.click(270, 640)
        pg.wait_for_timeout(4000); dump_dom(pg, "doc2")
        dump_dom(pg, "before-save")
        # remove inbox tag in web UI (explore-lock tag widget)
        if not try_click(pg, ["text=inbox"], "tag-inbox-remove"):
            print("inbox tag widget gate: see DOM dump", flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "tag-removed")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"],
                  "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
