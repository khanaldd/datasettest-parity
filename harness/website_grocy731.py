#!/usr/bin/env python3
"""grocy-731 website arm (LOCAL PREP ONLY): Grocy web shopping list Weekend,
add new product Parity Oats 731 amount 2. Expect Weekend. Explore: DOM only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_grocy731 import seed, get, BASE
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2500); dump_dom(pg, "web-login-0")
    fill_any(pg, ["input[name=username]"], "admin", "web-login-user")
    fill_any(pg, ["input[name=password]"], "admin", "web-login-pass")
    click_any(pg, ["#login-button", "button:has-text('OK')"], "web-login-submit")
    pg.wait_for_timeout(3500); dump_dom(pg, "web-login-after")
    pg.goto(BASE + "/shoppinglist", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "shoppinglist")
    if MODE != "explore":
        select_by_option(pg, "Weekend", "list-select")
        try_click(pg, ["text=Weekend"], "weekend-tab")
        pg.wait_for_timeout(1500); dump_dom(pg, "weekend")
        try_click(pg, ["button:has-text('Add')", "a:has-text('Add')",
                       "[aria-label*='add' i]"], "add")
        pg.wait_for_timeout(2000); dump_dom(pg, "add-form")
        for pat, val in [("product|name", "Parity Oats 731"), ("amount|quantity", "2")]:
            try: fill_by_label(pg, pat, val, pat)
            except Exception as e: print("fill miss", pat, e, flush=True)
        select_by_option(pg, "Weekend", "form-list")
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3500); dump_dom(pg, "after-save")
        # if product-create dialog appeared, complete it then re-save
        if try_click(pg, ["text=Create new product", "button:has-text('Create')"],
                     "create-product"):
            pg.wait_for_timeout(2000); dump_dom(pg, "product-form")
            select_by_option(pg, "Pantry", "location")
            select_by_option(pg, "Piece", "unit")
            dump_dom(pg, "before-save2")
            click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save2")
            pg.wait_for_timeout(3500); dump_dom(pg, "after-save2")
    b.close()
after = get(); write_result(before, after)
