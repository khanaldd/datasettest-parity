#!/usr/bin/env python3
"""invoiceninja-663: Mark-paid ON+Cash then OFF still saves payment_type_id Cash; right empty/null (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12909, "com.invoiceninja.app"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

_client, _token = None, None
def client():
    global _client, _token
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403,404))
    # first-run company/admin seed is explore-lock (React setup); login API variants printed, token memory only
    for path, body in [("/api/v1/login", {"email": "parity@example.invalid", "password": PASS}),
                       ("/api/v1/login", {"email": USER, "password": PASS})]:
        code, out = c.json("POST", path, body)
        data = out.get("data", [{}]) if isinstance(out, dict) else [{}]
        tok = data[0].get("token", {}).get("token") if data and isinstance(data[0], dict) else None
        print("login try", code, "token" if tok else str(out)[:240], flush=True)
        if tok:
            _token = tok; c.headers["X-API-TOKEN"] = tok; break
    if not _token:
        print("SEED GATE: create company/admin/vendor/category via React setup or API in explore; do not UI-only prove", flush=True)
    _client = c; return c
def _data(c, path):
    code, out = c.json("GET", path)
    print("get", path, code, str(out)[:600], flush=True)
    return out.get("data", []) if isinstance(out, dict) else []
def seed():
    c = client()
    for path, name in [("/api/v1/vendors","Parity Vendor"),("/api/v1/expense_categories","Parity Category")]:
        rows = _data(c, path)
        if _token and not any(r.get("name") == name for r in rows if isinstance(r, dict)):
            print("create", path, c.json("POST", path, {"name": name})[0], flush=True)
    return get()
def get():
    c = client(); out = []
    for r in _data(c, "/api/v1/expenses?per_page=100"):
        if isinstance(r, dict) and str(r.get("amount")) in ("75", "75.0", "75.00"):
            out.append({"id": r.get("id"), "amount": r.get("amount"), "payment_type_id": r.get("payment_type_id"), "payment_date": r.get("payment_date")})
    print("expenses75", out, flush=True); return {"expenses": out}
def do_task(tag, second=False):
    tap_any([], ["Expenses"], tag+"-expenses"); time.sleep(3); dump(tag+"-expenses-list")
    tap_any(["add","new"], ["New expense", "New", "+"], tag+"-new"); time.sleep(3); dump(tag+"-form")
    tap_any([], ["Vendor"], tag+"-vendor-field"); time.sleep(2); dump(tag+"-vendor-picker")
    tap_any([], ["Parity Vendor"], tag+"-pick-vendor"); time.sleep(2); dump(tag+"-vendor-picked")
    set_field(["amount"], ["Amount"], "75", tag+"-amount"); hide_kb()
    tap_any([], ["Category"], tag+"-cat-field"); time.sleep(2); dump(tag+"-cat-picker")
    tap_any([], ["Parity Category"], tag+"-pick-cat"); time.sleep(2); dump(tag+"-cat-picked")
    toggle_near("Mark paid", True, tag+"-paid-on"); time.sleep(2); dump(tag+"-paid-on-form")
    tap_any([], ["Payment type", "Payment Type"], tag+"-paytype-field"); time.sleep(2); dump(tag+"-paytype-picker")
    tap_any([], ["Cash"], tag+"-pick-cash"); time.sleep(2); dump(tag+"-cash-picked")
    toggle_near("Mark paid", False, tag+"-paid-off"); time.sleep(2); dump(tag+"-paid-off-form")  # BUG STEP
    dump(tag+"-before-save")
    tap_any(["save"], ["Save"], tag+"-save"); time.sleep(5); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
