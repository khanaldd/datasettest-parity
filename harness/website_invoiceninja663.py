#!/usr/bin/env python3
"""invoiceninja-663 React web expense: same task as app (vendor, amount 75,
category, Mark Paid ON + Cash, then OFF, save). Right: payment_type empty.
Form mapped 51719512354: headlessui comboboxes in order global-search,
Vendor, Client, Project, Category, User; Amount input[type=number];
switches Should-be-invoiced, Mark Paid, Convert, Add-Docs; Payment Type
is a native <select> shown after Mark Paid on."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_invoiceninja663 import seed, get, PORT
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

def mark_paid(pg, want, tag):
    sw = pg.locator("[role='switch']").nth(1)
    print("mark paid before", tag, sw.get_attribute("aria-checked"), flush=True)
    if (sw.get_attribute("aria-checked") == "true") != want:
        sw.click(); pg.wait_for_timeout(1200)
    print("mark paid after", tag, sw.get_attribute("aria-checked"), flush=True)
    dump_dom(pg, tag + "-after")
    assert (sw.get_attribute("aria-checked") == "true") == want, tag

before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_generic(pg, "parity@example.invalid", PASS, "web-login")
    pg.wait_for_timeout(3000); dump_dom(pg, "home")
    print("WEB GATE: React UI only (Flutter-web shares buggy code)", flush=True)
    pg.goto(WEB + "expenses/create", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "form")
    combo(pg, 1, "Parity Vendor", "vendor")
    amt = pg.locator("input[type='number']").first
    amt.click(); amt.fill("75"); pg.keyboard.press("Tab")
    pg.wait_for_timeout(800); dump_dom(pg, "amount-done")
    print("amount value", amt.input_value(), flush=True)
    combo(pg, 4, "Parity Category", "category")
    mark_paid(pg, True, "paid-on")
    sel = pg.locator("select").first
    sel.select_option(label="Cash"); pg.wait_for_timeout(1000)
    print("payment type value", sel.input_value(), flush=True)
    dump_dom(pg, "paytype-picked")
    mark_paid(pg, False, "paid-off")
    dump_dom(pg, "before-save")
    click_any(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
