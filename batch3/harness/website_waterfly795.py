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
        for pat, val in [("description", "Parity D795 weekly shop"),
                         ("amount", "42.50"), ("notes|note", "family d screening")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        for pat in ["Parity Cash Wallet", "Parity Groceries Store",
                    "Parity Food", "Parity Monthly Food", "parity-d-795"]:
            sel = select_by_option(pg, pat, "select-" + pat)
            print("select", pat, sel, flush=True)
            dump_dom(pg, "after-select")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Store')", "button:has-text('Save')",
                       "button[type=submit]"], "save")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
