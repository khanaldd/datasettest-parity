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
    drawer(tag)
    tap_any([], ["Recurring Expenses"], tag+"-recurring"); time.sleep(3)
    adb("shell", "input", "tap", "955", "2225"); time.sleep(3)
    dump(tag+"-form")
    adb("shell", "input", "tap", "540", "560"); time.sleep(2)
    dump(tag+"-vendor-picker")
    tap_any([], ["Parity Vendor"], tag+"-pick-vendor"); time.sleep(2)
    dump(tag+"-vendor-picked")
    adb("shell", "input", "tap", "540", "1355"); time.sleep(1)
    clear_field(); type_value("120"); hide_kb(); dump(tag+"-amount")
    # Convert currency lives on Settings tab (expense_edit_settings.dart)
    adb("shell", "input", "tap", "900", "338"); time.sleep(3)
    r=dump(tag+"-settings"); print("SETTINGS UI", texts(r), flush=True)
    if not try_tap([], ["Convert currency","Convert Currency"], tag+"-convert"):
        swipe("up", tag+"-settings-scroll"); time.sleep(1)
        r=dump(tag+"-settings2"); print("SETTINGS2 UI", texts(r), flush=True)
        try_tap([], ["Convert currency","Convert Currency"], tag+"-convert2")
    time.sleep(2); r=dump(tag+"-convert-after"); print("CONVERT AFTER", texts(r), flush=True)
    if not second:
        # Report route: delete default "US Dollar", retype it (no list
        # pops up in buggy; fixed resolves to USD id).
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        print("settings edits", [(n.get("text"),n.get("content-desc"),n.get("bounds")) for n in edits], flush=True)
        target=None
        for n in edits:
            if "Dollar" in (n.get("text") or "") or "USD" in (n.get("text") or ""):
                target=n; break
        if target is None and edits:
            target=edits[-1]
        if target is not None:
            tap_node(target); time.sleep(1); clear_field(); time.sleep(1)
            type_value("US Dollar"); time.sleep(2)
            r=dump(tag+"-currency-typed"); print("CURRENCY TYPED", texts(r), flush=True)
            try_tap([], ["US Dollar"], tag+"-usd-pick")
            hide_kb()
    dump(tag+"-before-save")
    adb("shell", "input", "tap", "838", "200"); time.sleep(4)
    dump(tag+"-after-save")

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
