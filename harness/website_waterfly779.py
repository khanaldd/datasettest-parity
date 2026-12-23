#!/usr/bin/env python3
"""waterfly-779 Firefly web default time website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_waterfly779 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, "parity@example.invalid", PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Transactions", "a:has-text('Transactions')"], "txns"); dump_dom(pg, "txns")
        try_click(pg, ["text=Create a new withdrawal", "button:has-text('New')", "a:has-text('Create')"], "new"); dump_dom(pg, "form")
        fill_by_label(pg, "description", "Parity Oslo shop", "desc")
        fill_by_label(pg, "amount", "42.50", "amount")
        # Firefly create form: source/destination/category/budget are
        # selects or autocomplete inputs; try select-by-label then fill.
        for lab, val in [("source", "Parity Checking"), ("destination", "Parity Store"),
                         ("category", "Parity Food"), ("budget", "Parity Monthly"),
                         ("tag", "parity-779"), ("note", "oslo tz")]:
            done = False
            for sel in [f"select[name*='{lab}' i]", f"select[id*='{lab}' i]"]:
                try:
                    pg.select_option(sel, label=val, timeout=3000); done = True
                    print("selected", lab, val, flush=True); break
                except Exception as e:
                    print("select miss", lab, sel, str(e)[:120], flush=True)
            if not done:
                try:
                    fill_by_label(pg, lab, val, lab)
                    pg.wait_for_timeout(800)
                    try_click(pg, [f"text={val}"], lab + "-suggest")
                except Exception as e:
                    print("fill miss", lab, str(e)[:160], flush=True)
            dump_dom(pg, "field-" + lab)
        print("accept default date/time untouched (same fixed clock)", flush=True)
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Submit')", "button[type=submit]"], "submit")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
