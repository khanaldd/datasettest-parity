#!/usr/bin/env python3
"""koharia-72 website arm (LOCAL PREP ONLY): Komga web mark book unread.
Expect progress cleared. MODE=explore: login+DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_koharia72 import seed, get, BASE, EMAIL
from common import PASS
from web_common import *
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    login_generic(pg, EMAIL, PASS, "web-login")
    dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Parity Series", "text=Parity Library"], "series")
        pg.wait_for_timeout(2000); dump_dom(pg, "series")
        try_click(pg, ["text=Parity Book"], "book")
        pg.wait_for_timeout(2000); dump_dom(pg, "book")
        # Book menu -> Mark as unread (label variants).
        if not try_click(pg, ["text=Mark as unread", "text=Mark unread"], "unread-direct"):
            try_click(pg, ["[aria-label*='menu' i]", "button:has-text('...')",
                           ".v-btn:has(.mdi-dots-vertical)"], "book-menu")
            pg.wait_for_timeout(1200); dump_dom(pg, "book-menu")
            click_any(pg, ["text=Mark as unread", "text=Mark unread"], "unread")
        pg.wait_for_timeout(1500); dump_dom(pg, "after-unread")
        try_click(pg, ["button:has-text('OK')", "button:has-text('Confirm')"], "confirm")
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = get()
write_result(before, after)
