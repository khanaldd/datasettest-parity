#!/usr/bin/env python3
"""invoiceninja-596: recurring expense, Convert currency on, delete the
default 'US Dollar' value and add it back (reporter route). Buggy field
is not connected to any list, so invoice_currency_id saves empty; fixed
rewires the dropdown so selecting US Dollar saves the USD id.
Company currency seeded EUR (reporter setup) so USD conversion is real
and a server/app default cannot mask the bug. Wrong empty, right USD.
Second route (buggy): enable Convert and leave the default untouched.
Made-up account only; token in memory, never printed."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from invoice_common import (setup_invoice, auth, rows, statics_id,
                            seed_common, _quiet)
PORT, PKG = 12700, "com.invoiceninja.app"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def seed_eur(c):
    eur = statics_id(c, "currencies", "EUR")
    comps = rows(c, "/api/v1/companies?per_page=10")
    print("companies", json.dumps(comps)[:1200], "eur_id", eur, flush=True)
    if not comps or not eur:
        print("EUR seed gate: no company/eur", flush=True); return
    comp = comps[0]
    settings = comp.get("settings") or {}
    if isinstance(settings, str):
        try: settings = json.loads(settings)
        except Exception: settings = {}
    print("company settings currency_id", settings.get("currency_id"),
          flush=True)
    if str(settings.get("currency_id")) == str(eur):
        return
    settings = dict(settings); settings["currency_id"] = eur
    code, out = _quiet(c, "PUT", f"/api/v1/companies/{comp['id']}",
                       {"settings": settings})
    print("company EUR put", code, str(out)[:600], flush=True)

def seed():
    c = seed_common(PORT, 120, recurring=True)
    seed_eur(c)
    return get()

def get():
    c = auth(PORT)
    usd = statics_id(c, "currencies", "USD")
    eur = statics_id(c, "currencies", "EUR")
    mine = [r for r in rows(c, "/api/v1/recurring_expenses?per_page=100")
            if isinstance(r, dict) and not r.get("is_deleted")
            and str(r.get("amount")) in ("120", "120.0", "120.00")]
    print("raw recurring120", mine, "usd_id", usd, "eur_id", eur,
          flush=True)
    if not mine:
        return {"invoice_currency_kind": None}
    cid = mine[-1].get("invoice_currency_id")
    kind = "USD" if usd and str(cid) == usd else \
        "empty" if cid in (None, "", 0, "0") else \
        "EUR" if eur and str(cid) == eur else f"other:{cid}"
    return {"invoice_currency_kind": kind}

def drawer(tag):
    adb("shell", "input", "tap", "70", "205"); time.sleep(3)
    r = dump(tag + "-drawer"); print("INV DRAWER", texts(r), flush=True)

def do_task(tag, second=False):
    # Details mapped from explore 51324885905: Vendor row y~562,
    # Amount y~1355, Currency (main) below Amount, Frequency Monthly
    # and Start Date defaulted. Convert currency is on Settings tab.
    drawer(tag)
    tap_any([], ["Recurring Expenses"], tag + "-recurring"); time.sleep(3)
    dump(tag + "-list")
    adb("shell", "input", "tap", "963", "2205")  # FAB +
    time.sleep(3); dump(tag + "-form")
    adb("shell", "input", "tap", "540", "562"); time.sleep(2)
    dump(tag + "-vendor-picker")
    tap_any([], ["Parity Vendor"], tag + "-pick-vendor"); time.sleep(2)
    dump(tag + "-vendor-picked")
    set_field(["amount"], ["Amount"], "120", tag + "-amount")
    hide_kb(); time.sleep(1); dump(tag + "-amount-done")
    adb("shell", "input", "tap", "900", "338")  # Settings tab
    time.sleep(3); dump(tag + "-settings")
    toggle_near("Convert currency", True, tag + "-convert-on")
    time.sleep(2); dump(tag + "-convert-on-form")
    if second:
        # Second route: leave the shown default currency untouched.
        dump(tag + "-before-save")
    else:
        # Reporter route: delete the default value, add US Dollar back.
        # Tap the convert-currency field (shows US Dollar), clear it,
        # type US Dollar; fixed shows a list to pick from, buggy none.
        if not try_tap([], ["US Dollar"], tag + "-currency-field"):
            print("currency field text tap miss; screenshot maps it",
                  flush=True)
        time.sleep(2); dump(tag + "-currency-open")
        clear_field(); time.sleep(1)
        type_value("US Dollar"); time.sleep(2)
        dump(tag + "-currency-typed")
        # Fixed: option list appears (exact US Dollar row). Buggy: the
        # only US Dollar text is the typed field itself; tapping it is
        # harmless and keeps the typed text in place.
        try_tap([], ["US Dollar"], tag + "-pick-usd")
        time.sleep(2); hide_kb(); time.sleep(1)
        dump(tag + "-before-save")
    tap_any(["save"], ["Save"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save")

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
