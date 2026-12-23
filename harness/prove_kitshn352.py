#!/usr/bin/env python3
"""kitshn-352 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'shopping_entries_include': ['salt', 'water']} Right: {'shopping_entries_exclude': ['salt', 'water']}
Seed/check: API discovery on ['/api/shopping-list-entry/', '/api/recipe/', '/api/shopping-list/'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: Tandoor seed recipe+foods salt/water ignore_shopping=true + list; dialog default selection is bug step (accept defaults, do not uncheck); token in memory."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import tandoor_seed_user_space, dismiss_anr, kitshn_onboarding
PORT = 12705
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'de.kitshn.android'
ENDPOINTS = ['/api/shopping-list-entry/', '/api/recipe/', '/api/shopping-list/']
STEPS = [('tap', ['Recipes']), ('tap', ['Parity Stew']), ('tap', ['More', 'More options', 'Menu', 'Overflow']), ('tap', ['Add to shopping', 'Add to shopping list', 'Shopping list']), ('tap', ['Add', 'Parity List', 'Shopping list']), ('save', [])]
_token = None
def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c
def auth_client():
    global _token
    c = client()
    if _token:
        c.headers["Authorization"] = "Bearer " + _token; return c
    def try_tok():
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
    if not try_tok():
        compose = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "..", "cases", "kitshn-352", "docker", "compose.yml")
        if not tandoor_seed_user_space(compose) or not try_tok():
            raise RuntimeError("kitshn-352 seed gate: Tandoor user/space seed failed")
    c.headers["Authorization"] = "Bearer " + _token
    return c
def _list(c, path):
    code, d = c.json("GET", path)
    print("get", path, code, str(d)[:700], flush=True)
    return d.get("results", d) if isinstance(d, dict) else d if isinstance(d, list) else []
def _ensure(c, path, name, extra=None):
    rows = _list(c, path)
    hit = next((r for r in rows if isinstance(r, dict) and r.get("name") == name), None)
    if hit:
        if extra:
            print("patch", path, hit.get("id"), c.json("PATCH", f"{path}{hit.get('id')}/", extra)[0], flush=True)
        return hit
    code, out = c.json("POST", path, {"name": name, **(extra or {})})
    print("create", path, name, code, str(out)[:400], flush=True)
    return out if isinstance(out, dict) else {}
def seed():
    c = auth_client()
    for r in _list(c, "/api/shopping-list-entry/"):
        if isinstance(r, dict):
            print("delete prior entry", r.get("id"), c.req("DELETE", f"/api/shopping-list-entry/{r.get('id')}/")[0], flush=True)
    foods = {}
    for name, ignore in [("salt", True), ("water", True), ("flour", False),
                         ("tomato", False), ("onion", False)]:
        foods[name] = _ensure(c, "/api/food/", name, {"ignore_shopping": ignore})
    unit = _ensure(c, "/api/unit/", "g")
    _ensure(c, "/api/shopping-list/", "Parity List")
    recipes = _list(c, "/api/recipe/")
    rec = next((r for r in recipes if isinstance(r, dict) and r.get("name") == "Parity Stew"), None)
    if rec:
        print("delete prior recipe", c.req("DELETE", f"/api/recipe/{rec.get('id')}/")[0], flush=True)
    steps = [{"instruction": "Cook Parity Stew", "ingredients": [
        {"food": {"id": foods[n].get("id"), "name": n},
         "unit": {"id": unit.get("id"), "name": "g"},
         "amount": 100, "note": ""} for n in foods]}]
    code, out = c.json("POST", "/api/recipe/",
                       {"name": "Parity Stew", "servings": 2, "steps": steps})
    print("create recipe", code, str(out)[:900], flush=True)
    if code not in (200, 201):
        raise RuntimeError(f"kitshn-352 seed gate: recipe create {code} {str(out)[:400]}")
    return get()
def get():
    c = auth_client(); names = []
    for r in _list(c, "/api/shopping-list-entry/"):
        if isinstance(r, dict):
            f = r.get("food"); names.append(f.get("name") if isinstance(f, dict) else f)
    print("kitshn352 entry foods", names, flush=True)
    if not names:
        return {"shopping_entries": []}
    if "salt" in names and "water" in names:
        return {"shopping_entries_include": ["salt", "water"]}
    if "salt" not in names and "water" not in names:
        return {"shopping_entries_exclude": ["salt", "water"]}
    return {"shopping_entries": names}
def do_task(tag, second=False):
    kitshn_onboarding(tag)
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
    dismiss_anr(tag); setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
