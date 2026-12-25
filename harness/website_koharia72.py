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
            # 51733893836: first .mdi-dots-vertical is Libraries sidebar
            # menu (Reorder/Scan...). Book toolbar dots are at ~330,95.
            print("dots positions", pg.evaluate("""() => [...document.querySelectorAll('.v-btn')].map((e,i)=>{const r=e.getBoundingClientRect();return [i,Math.round(r.x),Math.round(r.y),e.innerHTML.slice(0,80)]}).filter(x=>x[3].includes('dots'))"""), flush=True)
            pg.mouse.click(330, 95)
            pg.wait_for_timeout(1500); dump_dom(pg, "book-menu")
            click_any(pg, ["text=Mark as unread", "text=Mark unread",
                           "text=Mark as Unread", ".v-list-item:has-text('unread')"], "unread")
        pg.wait_for_timeout(1500); dump_dom(pg, "after-unread")
        try_click(pg, ["button:has-text('OK')", "button:has-text('Confirm')"], "confirm")
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = get()
write_result(before, after)
