#!/usr/bin/env python3
"""kitshn-338: shopping entry olive oil split food=oil unit=olive; right food olive oil unit tbsp amount 2 (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import tandoor_seed_user_space, dismiss_anr, tap_exact
PORT, PKG = 12914, "de.kitshn.android"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

_client, _token = None, None
def _seed_user_space():
    compose = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "cases", "kitshn-338", "docker", "compose.yml")
    return tandoor_seed_user_space(compose)
def client():
    global _client, _token
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403,404))
    def _try_token():
        global _token
        import urllib.request as _u, json as _j
        _req = _u.Request(BASE + "/api-token-auth/", data=_j.dumps({"username": USER, "password": PASS}).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with _u.urlopen(_req, timeout=30) as _r:
                code = _r.status; out = _j.loads(_r.read() or b"{}")
        except Exception as _e:
            code = getattr(_e, "code", 0); out = {}
        _token = out.get("token") if isinstance(out, dict) else None
        print("tandoor token", code, "ok" if _token else "fail", flush=True)
        return bool(_token)
    if not _try_token():
        _seed_user_space()
        if not _try_token():
            raise RuntimeError("seed gate: Tandoor user/space seed failed, token auth still 400 (51294242264); do not launch app into login-failed screen")
    c.headers["Authorization"] = "Bearer " + _token  # memory only
    _client = c; return c
def _list(c, path):
    code, d = c.json("GET", path)
    print("get", path, code, str(d)[:600], flush=True)
    return d.get("results", d) if isinstance(d, dict) else d if isinstance(d, list) else []
def seed():
    c = client()
    for r in _list(c, "/api/shopping-list-entry/"):
        if isinstance(r, dict) and "olive" in json.dumps(r).lower():
            print("delete prior entry", r.get("id"), c.req("DELETE", f"/api/shopping-list-entry/{r.get('id')}/")[0], flush=True)
    for path, name in [("/api/food/","olive oil"),("/api/unit/","tbsp")]:
        rows = _list(c, path)
        if _token and not any(r.get("name") == name for r in rows if isinstance(r, dict)):
            print("create", path, name, c.json("POST", path, {"name": name})[0], flush=True)
    return get()
def get():
    c = client(); out = []
    for r in _list(c, "/api/shopping-list-entry/"):
        if isinstance(r, dict) and ("olive" in json.dumps(r).lower() or "oil" in json.dumps(r).lower()):
            out.append(r)
    print("shopping olive", json.dumps(out)[:1600], flush=True)
    if not out:
        return {"food_unit": "absent"}
    e = out[0]
    def nm(v):
        return v.get("name") if isinstance(v, dict) else v
    food, unit, amount = nm(e.get("food")), nm(e.get("unit")), e.get("amount")
    print("kitshn338 parsed", food, unit, amount, flush=True)
    if food == "olive oil" and unit == "tbsp" and float(amount or 0) == 2:
        return {"food": "olive oil", "unit": "tbsp", "amount": 2}
    if food == "oil" and unit == "olive":
        return {"food_unit": "oil / olive (split)"}
    return {"food": food, "unit": unit, "amount": amount}
def do_task(tag, second=False):
    for i in range(6):  # welcome onboarding Next (desc) 51301687953
        r = dump(tag + f"-onboard{i}")
        if exact_nodes(r, "Shopping") or exact_nodes(r, "Shopping list"):
            break
        if not tap_exact(["Next", "Continue", "Done", "Skip"], tag + "-onboard-next"):
            break
        time.sleep(2)
    dump(tag + "-home")
    tap_any([], ["Shopping", "Shopping list"], tag+"-shopping"); time.sleep(3); dump(tag+"-shopping-list")
    tap_any(["add","fab"], ["Add", "New entry", "Add entry", "+"], tag+"-add"); time.sleep(2); dump(tag+"-entry-form")
    set_field(["food","ingredient","name"], ["Food", "Ingredient", "Name"], "olive oil", tag+"-food")
    time.sleep(2); dump(tag+"-suggestions")
    tap_any([], ["olive oil"], tag+"-pick-suggestion"); time.sleep(2); dump(tag+"-after-pick")  # BUG TRIGGER
    try: set_field(["amount"], ["Amount"], "2", tag+"-amount"); hide_kb()
    except Exception as e: print("amount miss", e, flush=True)
    try:
        # Unit field is right half of amount row (51327036120).
        adb("shell", "input", "tap", "800", "650"); time.sleep(2)
        r = dump(tag+"-unit-picker")
        print("UNIT PICKER", texts(r)[:20], flush=True)
        if not try_tap([], ["tbsp"], tag+"-pick-tbsp"):
            type_value("tb"); time.sleep(2); dump(tag+"-unit-typed")
            try_tap([], ["tbsp"], tag+"-pick-tbsp2")
        time.sleep(1.5); hide_kb()
    except Exception as e: print("unit miss", e, flush=True)
    dump(tag+"-before-save")
    tap_any(["save","add"], ["Save", "Add", "Confirm"], tag+"-save"); time.sleep(5); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    dismiss_anr(tag); setup_server_login(tag, APP_URL)
    time.sleep(5); r = dump(tag + "-ready"); print("READY UI", texts(r), flush=True)
    if find(r, substr="Login failed"):
        raise RuntimeError(f"setup gate: kitshn login failed ui={texts(r)}")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
