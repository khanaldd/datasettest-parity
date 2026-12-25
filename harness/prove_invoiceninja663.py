#!/usr/bin/env python3
"""invoiceninja-663: Mark-paid ON+Cash then OFF still saves payment_type_id Cash; right empty/null (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from invoice_common import setup_invoice, auth, rows, statics_id, seed_common, EMAIL
PORT, PKG = 12909, "com.invoiceninja.app"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def seed():
    seed_common(PORT, 75)
    return get()
def get():
    c = auth(PORT)
    cash = statics_id(c, "payment_types", "Cash")
    mine = [r for r in rows(c, "/api/v1/expenses?per_page=100")
            if isinstance(r, dict) and str(r.get("amount")) in ("75", "75.0", "75.00")]
    print("raw expenses75", mine, "cash_id", cash, flush=True)
    if not mine:
        return {"payment_type_kind": None}
    pid = mine[-1].get("payment_type_id")
    kind = "Cash" if cash and str(pid) == cash else \
        "empty" if pid in (None, "", 0, "0") else f"other:{pid}"
    return {"payment_type_kind": kind}
def drawer(tag):
    adb("shell", "input", "tap", "70", "205"); time.sleep(3)
    r = dump(tag + "-drawer"); print("INV DRAWER", texts(r), flush=True)

def do_task(tag, second=False):
    # Form mapped 51716654030 screenshot: Details rows Vendor 562,
    # Client 717, Project 872, Category 1027, User 1189, Amount 1350;
    # labels not in semantics, so coordinate taps for picker fields.
    # Mark paid / payment type are on the Settings tab (900,338).
    drawer(tag)
    tap_any([], ["Expenses"], tag+"-expenses"); time.sleep(3); dump(tag+"-expenses-list")
    adb("shell", "input", "tap", "963", "2205")  # FAB +
    time.sleep(3); dump(tag+"-form")
    adb("shell", "input", "tap", "540", "562"); time.sleep(2); dump(tag+"-vendor-picker")
    tap_any([], ["Parity Vendor"], tag+"-pick-vendor"); time.sleep(2); dump(tag+"-vendor-picked")
    adb("shell", "input", "tap", "540", "1027"); time.sleep(2); dump(tag+"-cat-picker")
    tap_any([], ["Parity Category"], tag+"-pick-cat"); time.sleep(2); dump(tag+"-cat-picked")
    set_field(["amount"], ["Amount"], "75", tag+"-amount"); hide_kb(); time.sleep(1)
    adb("shell", "input", "tap", "900", "338"); time.sleep(3); dump(tag+"-settings")
    toggle_near("Mark paid", True, tag+"-paid-on"); time.sleep(2); dump(tag+"-paid-on-form")
    if not try_tap([], ["Payment type", "Payment Type"], tag+"-paytype-field"):
        try:
            scroll_to("Payment type", tag+"-paytype-scroll")
            tap_any([], ["Payment type", "Payment Type"], tag+"-paytype-field2")
        except Exception as e:
            print("paytype field miss", e, flush=True); raise
    time.sleep(2); dump(tag+"-paytype-picker")
    tap_any([], ["Cash"], tag+"-pick-cash"); time.sleep(2); dump(tag+"-cash-picked")
    toggle_near("Mark paid", False, tag+"-paid-off"); time.sleep(2); dump(tag+"-paid-off-form")  # BUG STEP
    dump(tag+"-before-save")
    tap_any(["save"], ["Save"], tag+"-save"); time.sleep(5); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_invoice(tag, APP_URL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
