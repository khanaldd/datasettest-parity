#!/usr/bin/env python3
"""lissen-337 website arm (LOCAL PREP ONLY): ABS web player, Next chapter
11x to chapter 12, let it finish. Expect finished=true.
MODE=explore: login+DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lissen337 import seed, get, BASE
from common import USER, PASS
from web_common import *
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    login_generic(pg, USER, PASS, "web-login")
    dump_dom(pg, "home")
    if MODE != "explore":
        try_click(pg, ["text=Parity Audiobook", "text=Parity Books"], "book")
        pg.wait_for_timeout(2500); dump_dom(pg, "book")
        pg.evaluate("""() => { const b=[...document.querySelectorAll('button')].find(e=>e.textContent.includes('Play')); if(b) b.click(); }""")
        print("clicked play via evaluate", flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "player")
        for i in range(1, 12):
            pg.evaluate("""() => { const b=[...document.querySelectorAll('button,[aria-label]')].find(e=>(e.getAttribute('aria-label')||'').toLowerCase().includes('next') || e.textContent.includes('skip_next')); if(b) b.click(); }""")
            pg.wait_for_timeout(2000)
            print("web next chapter", i + 1, flush=True)
        dump_dom(pg, "final-chapter")
        print("waiting final chapter end + sync", flush=True)
        pg.wait_for_timeout(12000); dump_dom(pg, "ended")
    b.close()
after = get()
write_result(before, after)
