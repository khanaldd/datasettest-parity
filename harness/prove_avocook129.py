#!/usr/bin/env python3
"""avocook-129 attempt (CONTINUE-3C, NOT PROVEN). Seeded NC Cookbook
recipe (1 ingredient, 1 step); edit: add 2nd ingredient, insert
newline + 2nd line in step, save. Buggy: reload truncates step at
newline and loses 2nd ingredient server-side. Fixed/web: both kept.
Steps incl login counted in report."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, enable_app

PORT = 13031
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
NAME = "Parity Recipe 129"
ING2, LINE2 = "ParitySecondIngredient", "ParitySecondLine"

def _recipes(c):
    code, d = c.json("GET", "/apps/cookbook/api/v1/recipes")
    print("cookbook list", code, str(d)[:600], flush=True)
    return d if isinstance(d, list) else []

def seed():
    c = nc_client(PORT)
    ok = enable_app(c, "cookbook")
    print("cookbook enabled", ok, flush=True)
    if not ok:
        raise RuntimeError("seed gate: Cookbook app not enabled on NC pin")
    for r in _recipes(c):
        if isinstance(r, dict) and NAME in str(r.get("name", "")):
            print("delete prior recipe", r.get("id"),
                  c.req("DELETE",
                        f"/apps/cookbook/api/v1/recipes/{r.get('id')}")[0],
                  flush=True)
    body = {"name": NAME, "description": "seed", "recipeYield": 1,
            "recipeIngredient": ["1 ParityFirstIngredient"],
            "recipeInstructions": ["ParityFirstLine"],
            "keywords": "parity"}
    code, d = c.json("POST", "/apps/cookbook/api/v1/recipes", body)
    print("cookbook create", code, str(d)[:800], flush=True)
    if code not in (200, 201):
        raise RuntimeError(f"seed gate: recipe create HTTP {code}")
    return get()

def recipe_id():
    c = nc_client(PORT)
    for r in _recipes(c):
        if isinstance(r, dict) and NAME in str(r.get("name", "")):
            return r.get("id")
    return None

def get():
    c = nc_client(PORT)
    for r in _recipes(c):
        if isinstance(r, dict) and NAME in str(r.get("name", "")):
            code, d = c.json(
                "GET", f"/apps/cookbook/api/v1/recipes/{r.get('id')}")
            print("cookbook recipe", code, str(d)[:1600], flush=True)
            blob = json.dumps(d)
            return {"second_ingredient": ING2 in blob,
                    "second_line": LINE2 in blob}
    print("cookbook recipe absent", flush=True)
    return {"second_ingredient": False, "second_line": False,
            "absent": True}

def do_task(tag, second=False):
    # login/setup flow unknown (Expo): dump-driven generic setup
    for i in range(4):
        r = dump(tag + "-home"); print("AVO HOME", texts(r), flush=True)
        if exact_nodes(r, "Wait"):
            try_tap([], ["Wait"], tag + f"-anr-wait{i}"); time.sleep(4)
            continue
        break
    if try_tap([], ["Connect Nextcloud account"], tag + "-connect"):
        time.sleep(3); r = dump(tag + "-connect-form")
        print("CONNECT UI", texts(r), flush=True)
        if exact_nodes(r, "Wait"):
            try_tap([], ["Wait"], tag + "-anr-wait2"); time.sleep(5)
            r = dump(tag + "-connect-form2")
            print("CONNECT2 UI", texts(r), flush=True)
    # custom login fresh-dump per field by content-desc
    for desc, val in [("Nextcloud address", APP_URL),
                      ("Username", USER), ("App password", PASS)]:
        r = dump(tag + "-login-" + desc.split()[0])
        eds = [n for n in nodes(r) if "EditText" in n.get("class", "")
               and n.get("content-desc") == desc]
        print("LOGIN FIELD", desc, len(eds), flush=True)
        if not eds:
            raise RuntimeError("avocook gate: no login field " + desc)
        tap_node(eds[0]); time.sleep(1)
        clear_field(); type_value(val); hide_kb(); time.sleep(1)
    r = dump(tag + "-login-filled")
    print("LOGIN FILLED", texts(r), flush=True)
    tap_any([], ["Sign in"], tag + "-sign-in")
    time.sleep(8); r = dump(tag + "-after-signin")
    print("AFTER SIGNIN", texts(r), flush=True)
    if try_tap([], ["Skip"], tag + "-skip-onboard"):
        time.sleep(4)
    time.sleep(5); r = dump(tag + "-ready2")
    print("AVO READY", texts(r), flush=True)
    # open seeded recipe (sync may need pull/wait)
    for i in range(6):
        if try_tap([], [NAME], tag + f"-open{i}"):
            break
        swipe("down", tag + f"-refresh{i}"); time.sleep(4)
    else:
        raise RuntimeError(f"avocook gate: seeded recipe not listed "
                           f"ui={texts(dump(tag + '-list-miss'))}")
    time.sleep(3); r = dump(tag + "-recipe")
    print("RECIPE UI", texts(r), flush=True)
    if not try_tap(["edit"], ["Edit"], tag + "-edit"):
        try_tap([], ["More"], tag + "-more")
        time.sleep(2); r = dump(tag + "-more-menu")
        print("MORE MENU", texts(r), flush=True)
        tap_any([], ["Edit recipe", "Edit"], tag + "-edit2")
    time.sleep(3); r = dump(tag + "-editor")
    print("EDITOR UI", texts(r), flush=True)
    # add second ingredient
    if try_tap([], ["Add ingredient", "Add Ingredient", "+ Ingredient"],
               tag + "-add-ing"):
        time.sleep(2); dump(tag + "-ing-form")
    try:
        set_field(["ingredient"], ["Ingredient", "Amount"],
                  "2 " + ING2, tag + "-ing2")
    except Exception as e:
        print("ing2 field miss", e, flush=True); dump(tag + "-ing-miss")
    hide_kb(); dump(tag + "-ing-done")
    # edit first step: tap it, cursor end, newline, second line
    if not try_tap([], ["ParityFirstLine"], tag + "-step"):
        dump(tag + "-step-miss")
    time.sleep(2); dump(tag + "-step-editor")
    adb("shell", "input", "keyevent", "KEYCODE_MOVE_END")
    adb("shell", "input", "keyevent", "KEYCODE_ENTER")
    type_value(LINE2)
    if second:
        adb("shell", "input", "keyevent", "KEYCODE_MOVE_HOME")
        type_value("X")
    time.sleep(8)  # reported reload 'after a few seconds'
    dump(tag + "-after-newline-wait")
    hide_kb(); dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done", "Update"], tag + "-save")
    time.sleep(6); dump(tag + "-after-save")
    for i in range(6):
        state = get(); print("sync poll", i, state, flush=True)
        if state.get("second_ingredient") or state.get("second_line"):
            break
        time.sleep(10)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "app.avocook.mobile")
    launch(pkg, tag); time.sleep(6); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
