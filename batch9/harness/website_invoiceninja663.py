#!/usr/bin/env python3
"""invoiceninja-663 React web expense website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_invoiceninja663 import seed, get, PORT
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
        print("WEB GATE: React UI only (Flutter-web shares buggy code, not a reference)", flush=True)
        try_click(pg, ["text=Expenses"], "expenses"); dump_dom(pg, "expenses")
        try_click(pg, ["button:has-text('New Expense')", "text=New expense"], "new"); dump_dom(pg, "form")
        fill_by_label(pg, "amount", "75", "amount")
        dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Save')"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
