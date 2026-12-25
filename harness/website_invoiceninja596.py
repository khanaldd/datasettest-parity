#!/usr/bin/env python3
"""Invoice Ninja React web oracle: recurring expense 120, vendor,
convert currency to US Dollar. Right = invoice_currency_id USD."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_invoiceninja596 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width":1400,"height":1000})
    pg.goto(BASE+"/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg,"landing")
    try: login_generic(pg, "parity@example.invalid", PASS, "web-login")
    except Exception as e: print("login miss", e, flush=True)
    pg.wait_for_timeout(4000); dump_dom(pg,"home")
    for url in ["/expenses/recurring/create","/expenses/create","/expenses"]:
        pg.goto(BASE+url, wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); info=dump_dom(pg,"route"+url.replace("/","-"))
        if "Recurring" in str(info) or "Vendor" in str(info):
            break
    try_click(pg,["text=Recurring Expenses","text=Recurring"],"recurring")
    pg.wait_for_timeout(2000); dump_dom(pg,"recurring")
    try_click(pg,["text=New Recurring Expense","text=New Expense","button:has-text('New')"],"new")
    pg.wait_for_timeout(3000); dump_dom(pg,"form")
    # Vendor combobox
    try_click(pg,["text=Vendor"],"vendor-label"); pg.wait_for_timeout(1000)
    try_click(pg,["text=Parity Vendor"],"vendor-pick"); pg.wait_for_timeout(1000)
    dump_dom(pg,"vendor-done")
    try: fill_by_label(pg,"amount","120","amount")
    except Exception as e: print("amount miss",e,flush=True)
    dump_dom(pg,"amount-done")
    check_by_label(pg,"convert",True,"convert")
    try_click(pg,["text=Convert currency","text=Convert Currency"],"convert-label")
    pg.wait_for_timeout(1500); dump_dom(pg,"convert-done")
    try_click(pg,["text=US Dollar"],"usd"); pg.wait_for_timeout(1500)
    dump_dom(pg,"before-save")
    try_click(pg,["button:has-text('Save')","text=Save"],"save")
    pg.wait_for_timeout(5000); dump_dom(pg,"after-save")
    print("after state", get(), flush=True)
    b.close()
after = get(); write_result(before, after)
