#!/usr/bin/env python3
"""grocy-731 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 15 actions.
Bug: new product created from shopping-list entry reverts list to default;
saved shopping_list_id=default. Fixed 3.3.0 + web save Weekend id.
Seed via Grocy API: session login (default admin/admin, change-attempt) or
GROCY_API_KEY env; ensure location Pantry, unit Piece, lists Default/Weekend,
delete Parity Oats product + its list items each arm. IDs recorded in get()."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12303, "xyz.zedler.patrick.grocy"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
_c, _ids = None, {}

def client():
    global _c
    if _c:
        return _c
    c = Client(BASE); wait_health(c, "/")
    key = os.environ.get("GROCY_API_KEY")
    if key:
        c.headers["GROCY-API-KEY"] = key
    else:
        # default admin/admin session; then try creating an API key for app login
        code, html = c.req("GET", "/login")
        m = re.search(r'name="_token"[^>]*value="([^"]+)"', html)
        c.req("POST", "/login", {"username": "admin", "password": "admin",
              **({"_token": m.group(1)} if m else {})}, form=True)
        code, d = c.json("GET", "/api/objects/shopping_lists")
        print("session api probe", code, str(d)[:500], flush=True)
        if code != 200:
            raise RuntimeError("grocy API auth failed (explore: default creds/API key)")
    _c = c
    return c

def objects(c, entity):
    code, d = c.json("GET", f"/api/objects/{entity}")
    return d if isinstance(d, list) else []

def ensure(c, entity, name, extra=None):
    for r in objects(c, entity):
        if r.get("name") == name:
            return r["id"]
    code, d = c.json("POST", f"/api/objects/{entity}", {"name": name, **(extra or {})})
    print("ensure", entity, name, code, str(d)[:300], flush=True)
    if isinstance(d, dict) and d.get("created_object_id"):
        return d["created_object_id"]
    for r in objects(c, entity):
        if r.get("name") == name:
            return r["id"]
    raise RuntimeError(f"ensure {entity}/{name} failed code={code}")

def seed():
    c = client()
    loc = ensure(c, "locations", "Pantry")
    unit = ensure(c, "quantity_units", "Piece")
    lists = objects(c, "shopping_lists")
    print("lists raw", lists, flush=True)
    default_id = lists[0]["id"] if lists else ensure(c, "shopping_lists", "Default")
    # rename first list to Default if it has another name (id mapping is what counts)
    weekend_id = ensure(c, "shopping_lists", "Weekend")
    if str(weekend_id) == str(default_id):
        raise RuntimeError("seed gate: Weekend == default list id")
    _ids.update(default=str(default_id), weekend=str(weekend_id), loc=loc, unit=unit)
    for p in objects(c, "products"):
        if p.get("name") == "Parity Oats 731":
            for it in objects(c, "shopping_list"):
                if str(it.get("product_id")) == str(p["id"]):
                    c.json("DELETE", f"/api/objects/shopping_list/{it['id']}")
            c.json("DELETE", f"/api/objects/products/{p['id']}")
    print("seed ids", _ids, flush=True)
    return get()

def get():
    c = client()
    prod = next((p for p in objects(c, "products")
                 if p.get("name") == "Parity Oats 731"), None)
    if not prod:
        return {"product": "Parity Oats 731", "amount": None, "shopping_list": None}
    items = [i for i in objects(c, "shopping_list")
             if str(i.get("product_id")) == str(prod["id"])]
    print("list items raw", items, "ids", _ids, flush=True)
    if not items:
        return {"product": "Parity Oats 731", "amount": None, "shopping_list": None}
    it = items[0]
    lst = {"Weekend" if str(it.get("shopping_list_id")) == _ids.get("weekend")
           else "Default" if str(it.get("shopping_list_id")) == _ids.get("default")
           else str(it.get("shopping_list_id"))}
    return {"product": "Parity Oats 731",
            "amount": int(float(it.get("amount") or 0)),
            "shopping_list": next(iter(lst))}

def pick(tag, labels, value):
    tap_any([], labels, tag + "-open"); time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER", labels, texts(r), flush=True)
    tap_any([], [value], tag + "-value"); time.sleep(1.5); dump(tag + "-picked")

def do_task(tag, second=False):
    tap_any([], ["Shopping list", "Shopping lists"], tag + "-lists")
    time.sleep(2); dump(tag + "-list")
    tap_any(["fab", "add"], ["New entry", "Add", "New", "+"], tag + "-new-entry")
    time.sleep(2); dump(tag + "-entry-form")
    if second:  # alt route: product name first, then list selector
        set_field(["product", "name"], ["Product", "Name"], "Parity Oats 731", tag + "-product")
        pick(tag + "-list", ["Shopping list", "List"], "Weekend")
    else:
        pick(tag + "-list", ["Shopping list", "List"], "Weekend")
        set_field(["product", "name"], ["Product", "Name"], "Parity Oats 731", tag + "-product")
    tap_any([], ["Continue", "Next", "Create"], tag + "-continue")
    time.sleep(2); r = dump(tag + "-create-product"); print("CREATE", texts(r), flush=True)
    tap_any([], ["Create new product", "Create product", "Use input as name"],
            tag + "-create-new")  # BUG STEP: list selection lost here (buggy)
    time.sleep(2); dump(tag + "-product-form")
    try: pick(tag + "-location", ["Location"], "Pantry")
    except Exception as e: print("location miss", e, flush=True)
    try: pick(tag + "-unit", ["Quantity unit", "Unit"], "Piece")
    except Exception as e: print("unit miss", e, flush=True)
    dump(tag + "-before-save-product")
    tap_any([], ["Continue", "Save", "Next"], tag + "-save-product")
    time.sleep(2); dump(tag + "-after-save-product")
    set_field(["amount", "quantity"], ["Amount", "Quantity"], "2", tag + "-amount")
    hide_kb(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Add"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL, user="admin", password="admin",
                       extra_fields=[(["api_key", "apikey"], ["API key"],
                                      os.environ.get("GROCY_API_KEY", ""), "apikey")])
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
