#!/usr/bin/env python3
"""odk-34460 website arm: Enketo public link, same task/order.
Expect ratings good x8. Kill-check oracle early."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_odk34460 import seed, get, _state, BASE, RATINGS
import prove_odk34460 as P
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before_ids = seed()
url = f"{BASE}/-/{P._state['enketo_id']}?st={P._state['public_token']}"
print("enketo url (token hidden)", f"{BASE}/-/{P._state['enketo_id']}?st=...",
      flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 1200})
    pg.goto(url, wait_until="domcontentloaded", timeout=120000)
    for i in range(18):
        pg.wait_for_timeout(5000)
        if pg.locator("label:has-text('Monitoring')").count():
            break
        print("waiting enketo form", i, flush=True)
    dump_dom(pg, "enketo-form")
    # group1 selects (radio labels), integers, then ratings Good
    for label in ["Monitoring", "Distribution point",
                  "Under 30 minutes", "Yes"]:
        pg.locator(f"label:has-text('{label}')").first.click(timeout=15000)
        print("clicked", label, flush=True)
        pg.wait_for_timeout(600)
    for name, val in [("staff", "3"), ("beneficiaries", "0")]:
        pg.locator(f"input[name*='/{name}']").first.fill(val, timeout=15000)
        print("filled", name, val, flush=True)
        pg.wait_for_timeout(600)
    pg.wait_for_timeout(2000)
    dump_dom(pg, "enketo-group1-done")
    # eight rating Good radios: name contains rating field, value good
    for r in RATINGS:
        sel = f"input[name*='/{r}'][value='good']"
        pg.locator(sel).first.click(timeout=15000, force=True)
        print("rating good", r, flush=True)
        pg.wait_for_timeout(500)
    dump_dom(pg, "enketo-filled")
    pg.locator("#submit-form").first.click(timeout=15000)
    print("submit clicked", flush=True)
    pg.wait_for_timeout(6000)
    dump_dom(pg, "enketo-after-submit")
    b.close()
after = get(exclude=before_ids)
print("website after", after, flush=True)
write_result({"ratings": [None] * 8}, after)
