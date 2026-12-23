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
PORT = 12700
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'com.invoiceninja.app'
ENDPOINTS = ['/api/v1/recurring_expenses', '/api/v1/expenses', '/api/v1/vendors']
STEPS = [('tap', ['Expenses']), ('tap', ['Recurring expenses', 'Recurring']), ('tap', ['New recurring expense', 'New', 'Add']), ('tap', ['Vendor']), ('tap', ['Parity Vendor', 'Vendor']), ('field', ['Amount', '120']), ('tap', ['Frequency']), ('tap', ['Monthly']), ('tap', ['Convert currency', 'Convert']), ('tap', ['US Dollar', 'USD']), ('save', [])]
_token = None
def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c
def auth_client():
    global _token
    c = client()
    if _token: c.headers["Authorization"] = f"Bearer {_token}"
    return c
def discover(c):
    out_all = {}
    for path in ENDPOINTS:
        code, out = c.json("GET", path)
        print("discover", path, code, str(out)[:700], flush=True)
        out_all[path] = {"code": code, "body": str(out)[:2000]}
    return out_all
def seed():
    # Reset/seed same object each arm per cases/invoiceninja-596/docker/seed.md.
    # Explore run locks exact seed route/shape; do not fabricate success.
    c = auth_client(); before = discover(c)
    print("SEED GATE: apply seed.md reset for invoiceninja-596 (made-up account only); "
          "if seed object absent in discovery above, fix seed route in explore", flush=True)
    return before
def get():
    c = auth_client(); after = discover(c)
    print("CHECK invoiceninja-596: expect right={'invoice_currency_id': 'USD currency id (non-empty)'} vs wrong={'invoice_currency_id': 'empty/null'}", flush=True)
    return after
def do_task(tag, second=False):
    for n, (kind, labels) in enumerate(STEPS):
        name = f"{tag}-step{n}-{kind}"
        if kind == "tap":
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
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
