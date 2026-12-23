#!/usr/bin/env python3
"""invoiceninja-596 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'invoice_currency_id': 'empty/null'} Right: {'invoice_currency_id': 'USD currency id (non-empty)'}
Seed/check: API discovery on ['/api/v1/recurring_expenses', '/api/v1/expenses', '/api/v1/vendors'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: React web (not Flutter-web) equivalence, dart:io cleartext sign-in, company EUR + vendor/category seed, currency ids; token via login API in memory only."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from invoice_common import setup_invoice, auth, rows, statics_id, seed_common, EMAIL
PORT = 12700
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'com.invoiceninja.app'
ENDPOINTS = ['/api/v1/recurring_expenses', '/api/v1/expenses', '/api/v1/vendors']
STEPS = [('tap', ['Recurring Expenses']), ('fab', []), ('tap', ['Vendor']), ('tap', ['Parity Vendor', 'Vendor']), ('field', ['Amount', '120']), ('tap', ['Frequency']), ('tap', ['Monthly']), ('tap', ['Convert currency', 'Convert']), ('tap', ['US Dollar', 'USD']), ('save', [])]
def seed():
    seed_common(PORT, 120, recurring=True)
    return get()
def get():
    c = auth(PORT)
    usd = statics_id(c, "currencies", "USD")
    mine = [r for r in rows(c, "/api/v1/recurring_expenses?per_page=100")
            if isinstance(r, dict) and str(r.get("amount")) in ("120", "120.0", "120.00")]
    print("raw recurring120", mine, "usd_id", usd, flush=True)
    if not mine:
        return {"invoice_currency_kind": None}
    cid = mine[-1].get("invoice_currency_id")
    kind = "USD" if usd and str(cid) == usd else \
        "empty" if cid in (None, "", 0, "0") else f"other:{cid}"
    return {"invoice_currency_kind": kind}
def drawer(tag):
    adb("shell", "input", "tap", "70", "205"); time.sleep(3)
    r = dump(tag + "-drawer"); print("INV DRAWER", texts(r), flush=True)

def do_task(tag, second=False):
    drawer(tag)
    for n, (kind, labels) in enumerate(STEPS):
        name = f"{tag}-step{n}-{kind}"
        if kind == "fab":
            adb("shell", "input", "tap", "955", "2225"); time.sleep(3)
            dump(name + "-after")
        elif kind == "tap":
            if second and n == 0:  # alt route: scroll first
                swipe("up", name + "-alt-scroll")
            tap_any([], labels, name); time.sleep(2); dump(name + "-after")
        elif kind == "field":
            dump(tag + "-before-save")
            set_field([labels[0].lower()], labels[:1], labels[1], name); hide_kb()
        elif kind == "swipe_up":
            swipe("up", name)
        elif kind == "save":
            dump(tag + "-before-save")
            try_tap(["save", "done", "confirm"], ["Save", "Done", "Confirm", "Add", "OK", "Back"], name)
            time.sleep(3); dump(tag + "-after-save")
def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_invoice(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
