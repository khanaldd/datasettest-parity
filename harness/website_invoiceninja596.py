#!/usr/bin/env python3
"""invoiceninja-596 React web recurring expense: same task as app
(vendor, amount 120, monthly default, Convert currency on, select
US Dollar, save). Company EUR seeded by seed(). Right: USD id.
Form mapped run 51734673049: /recurring_expenses/create, combobox
Vendor nth(1), amount number, switches Should-be-invoiced/Mark Paid/
Convert/Add-Documents. React only; Flutter-web shares buggy code."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_invoiceninja596 import seed, get, PORT
from invoice_common import auth, rows, statics_id, _quiet
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"

def combo(pg, nth, value, tag):
    box = pg.locator("input[id^='headlessui-combobox-input-']").nth(nth)
    box.click(); pg.wait_for_timeout(800); dump_dom(pg, tag + "-open")
    box.fill(value); pg.wait_for_timeout(1500); dump_dom(pg, tag + "-typed")
    try:
        pg.locator("[role='option']", has_text=value).first.click(timeout=5000)
    except Exception:
        pg.locator(f"text={value}").last.click(timeout=10000)
    pg.wait_for_timeout(1000)
    print("combo picked", tag, box.input_value(), flush=True)
    dump_dom(pg, tag + "-picked")

before = seed(); print("website before", str(before)[:900], flush=True)
# USD client: invoice_currency_id is the client/invoice currency.
_c = auth(PORT); _usd = statics_id(_c, "currencies", "USD")
if not [r for r in rows(_c, "/api/v1/clients?per_page=100")
        if isinstance(r, dict) and r.get("name") == "Parity Client"]:
    print("client create", _quiet(_c, "POST", "/api/v1/clients",
          {"name": "Parity Client",
           "settings": {"currency_id": _usd}})[0], flush=True)
print("clients", [(r.get("name"), (r.get("settings") or {}).get("currency_id"))
      for r in rows(_c, "/api/v1/clients?per_page=100")
      if isinstance(r, dict)], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_generic(pg, "parity@example.invalid", PASS, "web-login")
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    print("WEB GATE: React UI only (Flutter-web shares buggy code)",
          flush=True)
    pg.goto(WEB + "recurring_expenses/create",
            wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "form")
    combo(pg, 1, "Parity Vendor", "vendor")
    combo(pg, 2, "Parity Client", "client")
    amt = pg.locator("input[type='number']").first
    amt.click(); amt.fill("120"); pg.keyboard.press("Tab")
    pg.wait_for_timeout(800); dump_dom(pg, "amount-done")
    print("amount value", amt.input_value(), flush=True)
    sw0 = pg.locator("[role='switch']").nth(0)  # Should be invoiced
    if sw0.get_attribute("aria-checked") != "true":
        sw0.click(); pg.wait_for_timeout(1500)
    print("invoiced after", sw0.get_attribute("aria-checked"), flush=True)
    dump_dom(pg, "invoiced-form")
    sw = pg.locator("[role='switch']").nth(2)  # Convert currency
    print("convert before", sw.get_attribute("aria-checked"), flush=True)
    if sw.get_attribute("aria-checked") != "true":
        sw.click(); pg.wait_for_timeout(1500)
    print("convert after", sw.get_attribute("aria-checked"), flush=True)
    assert sw.get_attribute("aria-checked") == "true"
    dump_dom(pg, "convert-form")
    dump_dom(pg, "before-save")
    click_any(pg, ["button:has-text('Save')", "button[type=submit]"],
              "save")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
