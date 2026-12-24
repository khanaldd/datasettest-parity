#!/usr/bin/env python3
"""immich-26280 website: +06:00 kept, 19:49 local (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_immich26280 import seed, get, BASE, EMAIL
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
    pg.wait_for_timeout(5000)
    try_click(pg, ["button:has-text('Acknowledge')"], "ack")
    pg.wait_for_timeout(2000); dump_dom(pg, "albums")
    if MODE != "explore":
        click_any(pg, ["text=Harbour Trip"], "album"); pg.wait_for_timeout(4000); dump_dom(pg, "album")
        pg.mouse.click(140, 450); pg.wait_for_timeout(3000); dump_dom(pg, "photo")
        try_click(pg, ["[aria-label*='info' i]", "button:has-text('Info')"], "info")
        pg.wait_for_timeout(2000); dump_dom(pg, "info")
        pg.mouse.click(1240, 290)  # pencil beside date in Info panel
        pg.wait_for_timeout(2500); dump_dom(pg, "dt-form")
        pg.mouse.click(640, 425); pg.keyboard.type("031420260749PM")
        pg.wait_for_timeout(1000); dump_dom(pg, "dt-filled")
        pg.mouse.click(640, 500); pg.keyboard.press("Control+a")
        pg.keyboard.type("Dhaka"); pg.wait_for_timeout(2000)
        dump_dom(pg, "tz-typed")
        try_click(pg, ["text=Asia/Dhaka", "text=Dhaka (+06:00)"], "tz-pick")
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Confirm')"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
