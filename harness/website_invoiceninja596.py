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
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"

def combo(pg, nth, value, tag):
    box = pg.locator("input[id^='headlessui-combobox-input-']").nth(nth)
    box.click(); pg.wait_for_timeout(800); dump_dom(pg, tag + "-open")
    box.fill(value); pg.wait_for_timeout(1500); dump_dom(pg, tag + "-typed")
    opt = pg.locator("[role='option']", has_text=value).first
    opt.click(timeout=10000); pg.wait_for_timeout(1000)
    print("combo picked", tag, box.input_value(), flush=True)
    dump_dom(pg, tag + "-picked")

before = seed(); print("website before", str(before)[:900], flush=True)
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
    amt = pg.locator("input[type='number']").first
    amt.click(); amt.fill("120"); pg.keyboard.press("Tab")
    pg.wait_for_timeout(800); dump_dom(pg, "amount-done")
    print("amount value", amt.input_value(), flush=True)
    sw = pg.locator("[role='switch']").nth(2)  # Convert currency
    print("convert before", sw.get_attribute("aria-checked"), flush=True)
    if sw.get_attribute("aria-checked") != "true":
        sw.click(); pg.wait_for_timeout(1500)
    print("convert after", sw.get_attribute("aria-checked"), flush=True)
    assert sw.get_attribute("aria-checked") == "true"
    dump_dom(pg, "convert-form")
    picked = False
    sels = pg.locator("select")
    print("select count", sels.count(), flush=True)
    for i in range(sels.count()):
        opts = sels.nth(i).evaluate(
            "e => [...e.options].map(o => o.text)")
        print("select", i, opts[:8], flush=True)
        if any("US Dollar" in o or o.strip() == "USD" for o in opts):
            lab = [o for o in opts if "US Dollar" in o][0] \
                if any("US Dollar" in o for o in opts) else "USD"
            sels.nth(i).select_option(label=lab)
            pg.wait_for_timeout(1000); picked = True
            print("currency select picked", lab,
                  sels.nth(i).input_value(), flush=True)
            break
    if not picked:
        n = pg.locator("input[id^='headlessui-combobox-input-']").count()
        print("combobox count", n, flush=True)
        combo(pg, n - 1, "US Dollar", "currency")
    dump_dom(pg, "before-save")
    click_any(pg, ["button:has-text('Save')", "button[type=submit]"],
              "save")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
