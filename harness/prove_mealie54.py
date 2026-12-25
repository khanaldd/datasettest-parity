#!/usr/bin/env python3
"""mealie-54 prove. Bug: recipe servings set 4->8, Add to meal plan saves
recipeScale=1.0 (default) on buggy 1.27.15; fixed 1.27.16 + website save
2.0. Recipe recipeServings stays 4. Seed via Mealie API (made-up account).
Step=one agent action incl login; locked journey enumerated in do_task."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT = 12980
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
EMAIL = "changeme@example.com"
MEALIE_PASS = "MyPassword"  # disposable default admin (DEFAULT_EMAIL env ignored in v3.31.0 run 51734152435)
RECIPE = "Parity Stew"
_dump = dump
def dump(tag):
    r = _dump(tag)
    for i in range(4):
        if texts(r):
            return r
        print("empty dump retry", tag, i, flush=True)
        time.sleep(4); r = _dump(f"{tag}-retry{i}")
    return r
_token = None

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404))
    return c

def auth_client():
    global _token
    c = client()
    if _token:
        c.headers["Authorization"] = "Bearer " + _token; return c
    for user, pw in [(EMAIL, MEALIE_PASS)]:
        code, out = c.json("POST", "/api/auth/token",
                           {"username": user, "password": pw}, form=True)
        tok = out.get("access_token") if isinstance(out, dict) else None
        print("mealie token", user, code, "ok" if tok else "fail", flush=True)
        if tok:
            _token = tok
            c.headers["Authorization"] = "Bearer " + tok; return c
    raise RuntimeError("mealie seed gate: auth failed (DEFAULT_EMAIL env?)")

def _items(d):
    if isinstance(d, dict):
        return d.get("items") or d.get("results") or []
    return d if isinstance(d, list) else []

def seed():
    c = auth_client()
    code, me = c.json("GET", "/api/users/self")
    print("mealie self", code, str(me)[:600], flush=True)
    # reset mealplans in wide range
    today = datetime.date.today()
    lo = (today - datetime.timedelta(days=30)).isoformat()
    hi = (today + datetime.timedelta(days=60)).isoformat()
    code, d = c.json("GET", f"/api/households/mealplans?start_date={lo}&end_date={hi}&perPage=100")
    for e in _items(d):
        if isinstance(e, dict) and e.get("id"):
            print("delete mealplan", e["id"],
                  c.req("DELETE", f"/api/households/mealplans/{e['id']}")[0], flush=True)
    # recipe: find or create, then PUT servings=4 + ingredients/instructions
    code, d = c.json("GET", "/api/recipes?perPage=100&search=Parity%20Stew")
    rows = _items(d)
    rec = next((r for r in rows if isinstance(r, dict)
                and r.get("name") == RECIPE), None)
    if not rec:
        code, out = c.json("POST", "/api/recipes", {"name": RECIPE})
        print("create recipe", code, str(out)[:500], flush=True)
        slug = out if isinstance(out, str) else (out or {}).get("slug")
        if not slug:
            code, d = c.json("GET", "/api/recipes?perPage=100&search=Parity%20Stew")
            rows = _items(d)
            rec = next((r for r in rows if isinstance(r, dict)
                        and r.get("name") == RECIPE), None)
            slug = rec.get("slug") if rec else None
        if not slug:
            raise RuntimeError(f"mealie seed gate: recipe create {code} {str(out)[:300]}")
    else:
        slug = rec.get("slug")
    code, full = c.json("GET", f"/api/recipes/{slug}")
    print("recipe full", code, str(full)[:900], flush=True)
    if not isinstance(full, dict):
        raise RuntimeError("mealie seed gate: recipe GET not dict")
    full["recipeServings"] = 4
    full["recipeYield"] = "4 servings"
    full["recipeYieldQuantity"] = 4
    full["description"] = "Parity stew description"
    # Ingredient needs food/unit objects or web scale edit is disabled
    # (RecipePageScale hasFoodOrUnit, v3.31.0 source).
    def ensure(kind, name):
        code, d = c.json("GET", f"/api/{kind}?perPage=100&search={name}")
        row = next((r for r in _items(d) if isinstance(r, dict)
                    and (r.get("name") or "").lower() == name), None)
        if not row:
            code, out = c.json("POST", f"/api/{kind}", {"name": name})
            print("create", kind, name, code, str(out)[:300], flush=True)
            row = out if isinstance(out, dict) and out.get("id") else None
        if not row:
            code, d = c.json("GET", f"/api/{kind}?perPage=100&search={name}")
            row = next((r for r in _items(d) if isinstance(r, dict)
                        and (r.get("name") or "").lower() == name), None)
        print("ensure", kind, name, row, flush=True)
        return {"id": row["id"], "name": row["name"]} if row else None
    food = ensure("foods", "potatoes")
    unit = ensure("units", "ml")
    full["recipeIngredient"] = [
        {"quantity": 2, "unit": None, "food": food, "note": "",
         "display": "2 potatoes", "title": None, "originalText": "2 potatoes"},
        {"quantity": 500, "unit": unit, "food": ensure("foods", "water"),
         "note": "", "display": "500 ml water", "title": None,
         "originalText": "500 ml water"}]
    full["recipeInstructions"] = [
        {"title": "", "text": "Cook Parity Stew slowly."}]
    code, out = c.json("PUT", f"/api/recipes/{slug}", full)
    print("put recipe", code, str(out)[:600], flush=True)
    return get()

def get():
    c = auth_client()
    today = datetime.date.today()
    lo = (today - datetime.timedelta(days=7)).isoformat()
    hi = (today + datetime.timedelta(days=30)).isoformat()
    code, d = c.json("GET", f"/api/households/mealplans?start_date={lo}&end_date={hi}&perPage=100")
    entries = [e for e in _items(d) if isinstance(e, dict)]
    print("mealplan entries", [(e.get("date"), e.get("entryType"),
          e.get("recipeScale"), (e.get("recipe") or {}).get("name")
          if isinstance(e.get("recipe"), dict) else e.get("recipeId"))
          for e in entries], flush=True)
    mine = [e for e in entries
            if (isinstance(e.get("recipe"), dict)
                and e["recipe"].get("name") == RECIPE)
            or e.get("title") == RECIPE]
    if not mine and entries:
        mine = entries
    scale = mine[-1].get("recipeScale") if mine else None
    code, rec = c.json("GET", "/api/recipes/parity-stew")
    servings = rec.get("recipeServings") if isinstance(rec, dict) else None
    return {"recipe_scale": float(scale) if scale is not None else None,
            "recipe_servings": float(servings) if servings is not None else None}

def do_task(tag, second=False):
    # Locked journey (agent actions, login counted in arm setup):
    # 1 tap Parity Stew, 2-5 tap servings + x4 (4->8), 6 tap menu/overflow,
    # 7 tap Add to meal plan, 8 tap date field/pick today if dialog needs,
    # 9 tap Dinner/entry type if needed, 10 tap Save/Confirm.
    r = dump(tag + "-home"); print("MEALIE HOME", texts(r), flush=True)
    if not exact_nodes(r, RECIPE):
        try_tap([], ["Recipes", "Home", "Search"], tag + "-recipes-tab")
        time.sleep(2); r = dump(tag + "-recipes")
        print("MEALIE RECIPES", texts(r), flush=True)
    tap_any([], [RECIPE], tag + "-open-recipe"); time.sleep(3)
    r = dump(tag + "-recipe"); print("MEALIE RECIPE", texts(r), flush=True)
    # servings stepper: exact + / Increase / content-desc variants
    for i in range(4):
        r = dump(f"{tag}-servings{i}")
        print(f"MEALIE SERVINGS {i}", texts(r), flush=True)
        if not try_tap([], ["+", "Increase servings", "Increase",
                            "Add serving", "Servings +"],
                       f"{tag}-serv-plus{i}"):
            # coordinate fallback: + icon right of servings value;
            # explore screenshot locks this; dump bounds in log
            raise RuntimeError(f"mealie servings + not found step {i} "
                               f"ui={texts(r)}")
        time.sleep(1)
    r = dump(tag + "-servings8"); print("MEALIE SERVINGS8", texts(r), flush=True)
    dump(tag + "-before-save-recipe")
    # menu / overflow then Add to meal plan (may be direct button)
    if not try_tap([], ["Add to meal plan", "Add to Meal Plan",
                        "Meal plan", "Plan"], tag + "-add-plan-direct"):
        try_tap([], ["More options", "More", "Menu", "Overflow", "⋮"],
                tag + "-overflow")
        time.sleep(2); r = dump(tag + "-menu")
        print("MEALIE MENU", texts(r), flush=True)
        tap_any([], ["Add to meal plan", "Add to Meal Plan",
                     "Add to meal planner", "Meal plan"],
                tag + "-add-plan")
    time.sleep(2); r = dump(tag + "-plan-dialog")
    print("MEALIE PLAN DIALOG", texts(r), flush=True)
    if second:
        # second route: Lunch entry type instead of Dinner/default
        try_tap([], ["Lunch"], tag + "-lunch"); time.sleep(1)
        r = dump(tag + "-plan-dialog2")
        print("MEALIE PLAN DIALOG2", texts(r), flush=True)
    else:
        try_tap([], ["Dinner"], tag + "-dinner"); time.sleep(1)
    dump(tag + "-before-save")
    tap_any([], ["Save", "Confirm", "Add", "OK", "Done"], tag + "-save-plan")
    time.sleep(3); r = dump(tag + "-after-save")
    print("MEALIE AFTER SAVE", texts(r), flush=True)

def _contains(r, sub):
    return [n for n in nodes(r)
            if sub.lower() in ((n.get("text") or "") + " " +
                               (n.get("content-desc") or "")).lower()]

def login_mealie(tag):
    # Locked login actions: tap English, tap Continue, type server,
    # tap username/password mode, type email, type password,
    # tap connect/login. (Generic setup typed password into the
    # username field, explore 51753429270.)
    for i in range(14):
        r = dump(f"{tag}-login{i}")
        print("MEALIE LOGIN", i, texts(r), flush=True)
        if _contains(r, "isn't responding"):
            hit = _contains(r, "Wait")
            if hit: tap_node(hit[0])
            time.sleep(8); continue
        if _contains(r, "Household & shopping list"):
            hit = _contains(r, "Save")
            if hit: tap_node(hit[0]); time.sleep(5)
            continue
        if _contains(r, "Quantities on the shopping list"):
            hit = _contains(r, "Exact quantities")
            if hit: tap_node(hit[0]); time.sleep(3)
            # possible Continue/Save below
            r = dump(tag + "-login-quant-after")
            print("MEALIE QUANT AFTER", texts(r), flush=True)
            for lab in ["Continue", "Save", "Done", "Finish"]:
                hit = _contains(r, lab)
                if hit:
                    tap_node(hit[-1]); time.sleep(4); break
            continue
        if _contains(r, "All set!"):
            hit = _contains(r, "Let's go")
            if hit: tap_node(hit[0]); time.sleep(5)
            continue
        if _contains(r, "AI recipe import"):
            hit = _contains(r, "Same as app language")
            if hit: tap_node(hit[0]); time.sleep(2)
            r = dump(tag + "-login-ai-after")
            print("MEALIE AI AFTER", texts(r), flush=True)
            if _contains(r, "Language for OCR"):
                hit = _contains(r, "Same as app language")
                if hit: tap_node(hit[0]); time.sleep(3)
                r = dump(tag + "-login-ai-after2")
                print("MEALIE AI AFTER2", texts(r), flush=True)
            for lab in ["Continue", "Save", "Done", "Finish", "Next",
                        "Skip"]:
                hit = _contains(r, lab)
                if hit:
                    tap_node(hit[-1]); time.sleep(4); break
            continue
        if _contains(r, "Welcome to Mealie"):
            hit = _contains(r, "English")
            if hit: tap_node(hit[0]); time.sleep(1)
            hit = _contains(r, "Continue")
            if hit: tap_node(hit[0]); time.sleep(2)
            continue
        if _contains(r, "Connect to your server") or \
                _contains(r, "Please configure"):
            edits = [n for n in nodes(r)
                     if "EditText" in n.get("class", "")]
            print("LOGIN EDITS", [(n.get("text"), n.get("bounds"))
                                   for n in edits], flush=True)
            vals = [APP_URL, EMAIL, MEALIE_PASS]
            for idx, val in enumerate(vals):
                for attempt in range(3):
                    r = dump(f"{tag}-login-field{idx}-{attempt}")
                    edits = [n for n in nodes(r)
                             if "EditText" in n.get("class", "")]
                    print("FIELD", idx, attempt,
                          [(n.get("text"), n.get("bounds")) for n in edits],
                          flush=True)
                    cur = (edits[idx].get("text") or "") if idx < len(edits) else ""
                    if cur == val or (idx == 2 and set(cur) <= {"\u2022"}
                                      and len(cur) == len(val)):
                        break
                    if idx >= len(edits):
                        swipe("up", f"{tag}-login-field-scroll{idx}")
                        continue
                    tap_node(edits[idx]); time.sleep(1)
                    adb("shell", "input", "keyevent", "KEYCODE_MOVE_END")
                    for _ in range(40):
                        adb("shell", "input", "keyevent", "KEYCODE_DEL")
                    type_value(val); hide_kb(); time.sleep(1)
            r = dump(tag + "-login-filled")
            print("MEALIE LOGIN FILLED", texts(r), flush=True)
            hit = _contains(r, "Let the app create an API key")
            if hit and not _contains(r, EMAIL):
                tap_node(hit[0]); time.sleep(2); continue
            r = dump(tag + "-login-bottom")
            if not _contains(r, "Log in & connect"):
                swipe("up", tag + "-login-scroll")
                r = dump(tag + "-login-bottom2")
            print("MEALIE LOGIN BOTTOM", texts(r), flush=True)
            pass  # fields verified above
            for lab in ["Log in & connect", "Connect", "Login",
                        "Log in", "Save", "Continue", "Done"]:
                hit = _contains(r, lab)
                if hit:
                    print("login tap", lab, flush=True)
                    tap_node(hit[-1]); time.sleep(5); break
            r = dump(tag + "-login-after")
            print("MEALIE LOGIN AFTER", texts(r), flush=True)
            if _contains(r, "Household & shopping list"):
                hit = _contains(r, "Save")
                if hit: tap_node(hit[0]); time.sleep(5)
                r = dump(tag + "-login-household-after")
                print("MEALIE HOUSEHOLD AFTER", texts(r), flush=True)
                continue
            if not _contains(r, "Please configure"):
                return
            continue
        return
    raise RuntimeError("mealie login gate")


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "com.walfrosch92.mealie_recipes")
    launch(pkg, tag)
    # login actions: type server, type email, type password, tap login
    login_mealie(tag)
    time.sleep(8); r = dump(tag + "-ready")
    if not texts(r):
        print("empty after onboarding, relaunch", flush=True)
        launch(pkg, tag + "-relaunch"); time.sleep(8)
        dump(tag + "-ready2")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
