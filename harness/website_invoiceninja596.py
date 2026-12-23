#!/usr/bin/env python3
"""invoiceninja-596 website arm (LOCAL PREP ONLY, not run, NOT PROVEN).
Same task as app; expect right={'invoice_currency_id': 'USD currency id (non-empty)'}. Explore: DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_invoiceninja596 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB_LABELS = ['Expenses', 'Recurring', 'New recurring expense', 'Convert currency', 'US Dollar', 'Save']
before = seed(); print("website before", str(before)[:800], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, "parity@example.invalid", PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        for n, lab in enumerate(WEB_LABELS):
            dump_dom(pg, f"step{n}-before")
            if lab in ("Save", "Confirm", "Add"): dump_dom(pg, "before-save")
            try_click(pg, [f"text={lab}", f"button:has-text('{lab}')",
                           f"[aria-label*='{lab}' i]"], f"step{n}")
            pg.wait_for_timeout(2000); dump_dom(pg, f"step{n}-after")
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
