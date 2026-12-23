#!/usr/bin/env python3
"""waterfly-795 website arm (LOCAL PREP ONLY): Firefly web new withdrawal,
source Parity Cash Wallet, budget Parity Monthly Food. Expect budget saved.
MODE=explore: seed+login+DOM only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_waterfly795 import seed, get, BASE, EMAIL
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, EMAIL, PASS, "web-login")
    dump_dom(pg, "home")
    if MODE != "explore":
        pg.goto(BASE + "/transactions/create/withdrawal",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "create")
        for i in range(15):
            try:
                pg.click("button:has-text('Next')", timeout=2000); pg.wait_for_timeout(1000)
            except Exception:
                break
        dump_dom(pg, "tour-done")
        for pat, val in [("description", "Parity D795 weekly shop"),
                         ("amount", "42.50"), ("notes|note", "family d screening")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        for pat in ["Parity Cash Wallet", "Parity Groceries Store",
                    "Parity Food", "Parity Monthly Food", "parity-d-795"]:
            sel = select_by_option(pg, pat, "select-" + pat)
            print("select", pat, sel, flush=True)
            dump_dom(pg, "after-select")
        for ph, val in [("Source account", "Parity Cash Wallet"),
                        ("Destination account", "Parity Groceries Store"),
                        ("Category", "Parity Food")]:
            try:
                pg.fill(f"input[placeholder='{ph}']", val, timeout=5000)
                pg.wait_for_timeout(2000); dump_dom(pg, "ac-" + ph)
                pg.click(f"text={val}", timeout=5000); pg.wait_for_timeout(1000)
            except Exception as e:
                print("autocomplete miss", ph, e, flush=True)
        for sel in [".introjs-skipbutton", "button:has-text('Skip')", ".introjs-tooltip .introjs-skipbutton"]:
            try: pg.click(sel, timeout=1500)
            except Exception: pass
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1000)
        dump_dom(pg, "before-save")
        print("submit click", pg.evaluate("""() => {
          const els=[...document.querySelectorAll('button,input[type=submit]')];
          const el=els.find(e=>(e.textContent||e.value||'').trim()==='Submit');
          if(el){el.scrollIntoView(); el.click(); return 'clicked '+el.tagName;}
          return 'not found '+els.map(e=>(e.textContent||e.value||'').trim()).join('|');
        }"""), flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
