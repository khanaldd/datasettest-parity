#!/usr/bin/env python3
"""immich-4691 website: descriptions stored in full (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_immich4691 import seed, get, BASE, EMAIL, DESCS
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/auth/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, EMAIL, PASS, "web-login")
    pg.goto(BASE + "/albums", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "albums")
    try_click(pg, ["button:has-text('Acknowledge')"], "ack")
    pg.wait_for_timeout(2000); dump_dom(pg, "albums-ack")
    if MODE != "explore":
        click_any(pg, ["button:has-text('Create album')",
                       "[aria-label*='create album' i]"], "create-album")
        pg.wait_for_timeout(2500); dump_dom(pg, "create-form")
        fill_by_label(pg, "album|name|title", "Harbour Parity4691", "album-name")
        dump_dom(pg, "before-save-album")
        click_any(pg, ["button:has-text('Create')", "button[type=submit]"],
                  "album-confirm")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-album")
        try_click(pg, ["button:has-text('Add photos')",
                       "button:has-text('Add assets')"], "add-photos")
        pg.wait_for_timeout(3000); dump_dom(pg, "picker")
        for i in range(3):
            pg.mouse.click(250 + i * 220, 350); pg.wait_for_timeout(800)
            dump_dom(pg, f"select{i}")
        dump_dom(pg, "before-save-add")
        click_any(pg, ["button:has-text('Add')", "button:has-text('Done')"],
                  "add-confirm")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-add")
        pg.mouse.click(300, 400); pg.wait_for_timeout(3000)
        dump_dom(pg, "photo")
        for i, desc in enumerate(DESCS):
            try_click(pg, ["[aria-label*='info' i]",
                           "button:has-text('Info')"], f"info{i}")
            pg.wait_for_timeout(2000); dump_dom(pg, f"info{i}-open")
            fill_by_label(pg, "description", desc, f"desc{i}")
            dump_dom(pg, f"desc{i}-before-save")
            pg.keyboard.press("Tab"); pg.wait_for_timeout(3000)
            dump_dom(pg, f"desc{i}-after-save")
            try_click(pg, ["[aria-label*='next' i]"], f"next{i}")
            pg.wait_for_timeout(2000)
        dump_dom(pg, "before-save"); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
