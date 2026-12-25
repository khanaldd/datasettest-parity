#!/usr/bin/env python3
"""invoiceninja-596: recurring expense 120, Convert Currency on, change
the Settings Currency field from Euro (EUR company seeded) to US Dollar
by deleting the value and typing it back (reporter route). Buggy field
is not connected to any currency list, so invoice_currency_id does not
become USD; fixed rewires the dropdown and saves USD id.
Mapped explore 51734693114: Settings tab, Convert Currency toggle,
Currency=Euro row y~1080, Exchange Rate, Converted Amount below it
(do NOT type there). Second route: clear via X, then type US Dollar.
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
    if not comps or not eur:
        print("EUR seed gate: no company/eur", flush=True); return
    comp = comps[0]
    settings = comp.get("settings") or {}
    if isinstance(settings, str):
        try: settings = json.loads(settings)
        except Exception: settings = {}
    print("company settings currency_id", settings.get("currency_id"),
          "eur_id", eur, flush=True)
    if str(settings.get("currency_id")) == str(eur):
        return
    settings = dict(settings); settings["currency_id"] = eur
    code, out = _quiet(c, "PUT", f"/api/v1/companies/{comp['id']}",
                       {"settings": settings})
    print("company EUR put", code, str(out)[:300], flush=True)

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
    print("raw expenses120", [r for r in rows(c, "/api/v1/expenses?per_page=100")
          if isinstance(r, dict) and str(r.get("amount")) in ("120", "120.0", "120.00")],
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
    if not try_tap([], ["Convert Currency", "Convert currency"],
                   tag + "-convert"):
        raise RuntimeError("Convert Currency toggle not found")
    time.sleep(2); dump(tag + "-convert-on-form")
    if not second:  # reporter route: delete default value first
        adb("shell", "input", "tap", "933", "1060")  # X clear Euro
        time.sleep(2); dump(tag + "-currency-cleared")
    # Currency field row (Euro), NOT Converted Amount below it.
    adb("shell", "input", "tap", "400", "1080"); time.sleep(2)
    dump(tag + "-currency-open")
    for attempt in range(4):
        clear_field(); time.sleep(1)
        type_value("US Dollar"); time.sleep(2)
        r = dump(tag + f"-currency-typed{attempt}")
        vals = [(n.get("text") or "") for n in nodes(r)
                if "EditText" in n.get("class", "")]
        print("FILTER VALS", attempt, vals, flush=True)
        if "US Dollar" in vals:
            break
    else:
        raise RuntimeError(f"currency filter never typed vals={vals}")
    adb("shell", "input", "tap", "540", "360")  # US Dollar option row
    time.sleep(2); r = dump(tag + "-pick-usd")
    print("PICK USD", texts(r), flush=True)
    if any("US Dollar" == (n.get("text") or "") and "EditText" in n.get("class","") for n in nodes(r)):
        adb("shell", "input", "tap", "540", "360"); time.sleep(2)
        dump(tag + "-pick-usd2")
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
