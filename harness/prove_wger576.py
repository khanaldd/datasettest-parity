#!/usr/bin/env python3
"""wger-576 prove. Buggy 1.8.4 sends naive local nutrition-diary datetime;
server TIME_ZONE=Europe/Berlin interprets it as Berlin time. Fixed 1.9.0
(PR #891) sends UTC. Device TZ America/New_York: stored instant is 6h early
on buggy (hours_off=-6), exact on fixed/website (hours_off=0).
Goal local date/time = form defaults (today, now NY), read from UI fields."""
import os, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from zoneinfo import ZoneInfo

PORT = 12950
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'de.wger.flutter'
PLAN = "Parity576"
ING = "Parity576 Oats"
_token = None
_ing_id = None
_goal = None  # (date_str, time_str) local NY

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c

def auth_client():
    global _token
    c = client()
    if not _token:
        print("register", c.json("POST", "/api/v2/register/",
              {"username": USER, "password": PASS, "email": f"{USER}@example.com"})[0], flush=True)
        code, out = c.json("POST", "/api/v2/token", {"username": USER, "password": PASS})
        print("token", code, list(out) if isinstance(out, dict) else type(out), flush=True)
        if isinstance(out, dict):
            _token = out.get("access") or out.get("token")
    if not _token:
        raise RuntimeError("SEED GATE: wger token not obtained")
    c.headers["Authorization"] = f"Bearer {_token}"
    return c

def _results(out):
    return out.get("results", []) if isinstance(out, dict) else []

def ensure_ingredient(c):
    global _ing_id
    if _ing_id:
        return _ing_id
    code, out = c.json("GET", "/api/v2/ingredient/?limit=200")
    print("ingredient list", code, "count", out.get("count") if isinstance(out, dict) else out, flush=True)
    for ing in _results(out):
        if ing.get("name") == ING:
            _ing_id = ing["id"]; print("ingredient exists", _ing_id, flush=True); return _ing_id
    # API POST /ingredient/ is 405 and fresh server has 0 ingredients
    # (website run 51716117446). Seed via Django shell in web container.
    import subprocess
    compose = os.path.join(os.path.dirname(__file__), "..", "cases",
                           "wger-576", "docker", "compose.yml")
    script = (
        "from wger.nutrition.models import Ingredient;"
        "from wger.core.models import Language;"
        "print('languages', list(Language.objects.values_list('id','short_name')[:10]));"
        "lang = Language.objects.filter(short_name='en').first() or Language.objects.first();"
        "ing, created = Ingredient.objects.get_or_create(name='Parity576 Oats',"
        " defaults=dict(language=lang, energy=100, protein=10, carbohydrates=20,"
        " carbohydrates_sugar=5, fat=5, fat_saturated=1, fiber=3, sodium='0.1',"
        " license_author='parity'));"
        "print('ingredient seeded', ing.id, ing.name, created)")
    r = subprocess.run(["docker", "compose", "-f", compose, "exec", "-T", "web",
                        "./manage.py", "shell", "-c", script],
                       capture_output=True, text=True, timeout=300)
    print("ingredient shell seed rc", r.returncode,
          (r.stdout or "")[-800:], (r.stderr or "")[-800:], flush=True)
    code, out = c.json("GET", "/api/v2/ingredient/?limit=200")
    for ing in _results(out):
        if ing.get("name") == ING:
            _ing_id = ing["id"]; print("ingredient seeded id", _ing_id, flush=True); return _ing_id
    # stock ingredient fallback: rename-free, use first stock and search its name
    code, out = c.json("GET", "/api/v2/ingredient/?limit=5")
    rows = _results(out)
    if rows:
        _ing_id = rows[0]["id"]
        print("SEED FALLBACK stock ingredient", rows[0].get("name"), _ing_id, flush=True)
        return _ing_id
    raise RuntimeError("SEED GATE: no ingredient available/creatable")

def seed():
    c = auth_client()
    ensure_ingredient(c)
    code, out = c.json("GET", "/api/v2/nutritiondiary/?limit=200")
    print("diary list", code, "count", out.get("count") if isinstance(out, dict) else str(out)[:300], flush=True)
    for e in _results(out):
        print("delete diary", e.get("id"), c.req("DELETE", f"/api/v2/nutritiondiary/{e['id']}/")[0], flush=True)
    for ep in ("/api/v2/nutritionplan/", "/api/v2/nutritionalplan/"):
        code, out = c.json("GET", ep + "?limit=100")
        print("plans", ep, code, "count", out.get("count") if isinstance(out, dict) else str(out)[:200], flush=True)
        for p in _results(out):
            if p.get("description") == PLAN:
                print("delete plan", p.get("id"), c.req("DELETE", f"{ep}{p['id']}/")[0], flush=True)
    return get()

def get():
    c = auth_client()
    code, out = c.json("GET", "/api/v2/nutritiondiary/?limit=200")
    rows = [e for e in _results(out) if e.get("ingredient") == _ing_id]
    rows.sort(key=lambda e: e.get("id") or 0)
    print("diary rows", [(e.get("id"), e.get("datetime"), str(e.get("amount")), e.get("plan"), e.get("meal")) for e in rows], flush=True)
    if not rows or not _goal:
        return {"hours_off": None, "amount": None, "log_count": len(rows)}
    e = rows[-1]
    stored = datetime.datetime.fromisoformat(str(e["datetime"]).replace("Z", "+00:00"))
    if stored.tzinfo is None:
        stored = stored.replace(tzinfo=ZoneInfo("Europe/Berlin"))
    goal_local = datetime.datetime.fromisoformat(f"{_goal[0]}T{_goal[1]}").replace(tzinfo=ZoneInfo("America/New_York"))
    hours = (stored - goal_local).total_seconds() / 3600
    print("stored", stored.isoformat(), "goal", goal_local.isoformat(), "hours_off", hours, flush=True)
    amt = float(e["amount"])
    # Website form default carries seconds; goal is minute-precision.
    # Round only within 6 minutes of a whole hour (raw values printed).
    rounded = round(hours)
    return {"hours_off": rounded if abs(hours - rounded) < 0.1 else hours,
            "amount": int(amt) if amt == int(amt) else amt}

def set_device_tz(tag):
    print("tz before", adb("shell", "getprop", "persist.sys.timezone").stdout.strip(),
          adb("shell", "date").stdout.strip(), flush=True)
    adb("root"); time.sleep(2)
    adb("shell", "settings", "put", "global", "auto_time_zone", "0")
    adb("shell", "settings", "put", "global", "time_zone", "America/New_York")
    adb("shell", "setprop", "persist.sys.timezone", "America/New_York")
    print("alarm svc", adb("shell", "service", "call", "alarm", "3", "s16",
          "America/New_York").stdout.strip(), flush=True)
    adb("shell", "am", "broadcast", "-a", "android.intent.action.TIMEZONE_CHANGED",
        "--es", "time-zone", "America/New_York")
    time.sleep(2)
    print("tz after", adb("shell", "getprop", "persist.sys.timezone").stdout.strip(),
          adb("shell", "date").stdout.strip(), flush=True)

def tap_fab(r, tag, rightmost=True):
    cands = [n for n in nodes(r) if n.get("clickable") == "true"]
    def xy(n):
        import re
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds") or "")
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    fab = [n for n in cands if xy(n)[1] > 1700 and xy(n)[0] > 600]
    print("fab cands", [(n.get("text"), n.get("content-desc"), n.get("bounds")) for n in fab], flush=True)
    if not fab:
        raise RuntimeError(f"no FAB found ui={texts(r)}")
    fab.sort(key=lambda n: xy(n)[0], reverse=rightmost)
    tap_node(fab[0]); time.sleep(2.5)

def wger_setup(tag):
    """51300843003: generic setup spliced server/user/pass across the
    Flutter login (desc-only buttons, server field https://wger.de).
    Drive by EditText order + desc taps, verify each field."""
    r = dump(tag + "-setup0"); print("WGER SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Use custom server"):
        tap_any([], ["Use custom server"], tag + "-custom"); time.sleep(2)
    # Fill EditTexts in order as they appear: username, password, server
    # (server prefilled https://wger.de). Identify server by its value.
    for attempt in range(6):
        r = dump(tag + f"-form{attempt}"); print("WGER FORM", texts(r), flush=True)
        if exact_nodes(r, "An Error Occurred!"):
            # Fixed 1.9.0 first-launch/sync error dialog over login form
            # (full 51746383616 fixed-1); OK returns to form.
            tap_any([], ["OK"], tag + "-setup-error-ok"); time.sleep(3)
            continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        vals = [(n.get("text") or "") for n in edits]
        print("wger edits", vals, flush=True)
        server_i = next((i for i, v in enumerate(vals) if "wger.de" in v or v.startswith("http")), None)
        if server_i is not None and vals[server_i] != APP_URL:
            tap_node(edits[server_i]); time.sleep(0.8); clear_field(); type_value(APP_URL); hide_kb(); continue
        others = [i for i in range(len(edits)) if i != server_i]
        # username = first other not containing pass/masked; password = next
        done_user = any(v == USER for v in vals)
        done_pass = any(v and set(v) <= {"\u2022", "*"} for v in vals)
        if not done_user and others:
            tap_node(edits[others[0]]); time.sleep(0.8); clear_field(); type_value(USER); hide_kb(); continue
        if not done_pass and len(others) > 1:
            tap_node(edits[others[1]]); time.sleep(0.8); clear_field(); type_value(PASS); hide_kb(); continue
        if not done_pass:
            swipe("up", tag + "-form-scroll"); continue
        break
    hide_kb(); r = dump(tag + "-setup-filled"); print("WGER FILLED", texts(r), flush=True)
    for _ in range(3):
        if not exact_nodes(r, "An Error Occurred!"):
            break
        tap_any([], ["OK"], tag + "-setup-error-ok2"); time.sleep(3)
        r = dump(tag + "-setup-filled2"); print("WGER FILLED2", texts(r), flush=True)
    # Log in button is desc-only; tap lowest exact desc.
    cands = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "Log in"]
    if not cands: raise RuntimeError(f"wger setup: no Log in button ui={texts(r)}")
    cands.sort(key=lambda n: center(n)[1]); tap_node(cands[-1]); time.sleep(7)
    r = dump(tag + "-after-setup"); print("WGER AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if find(r, substr="Couldn't connect to server"):
        # App synced exercises then showed this (51302814988); OK -> home.
        try_tap([], ["OK"], tag + "-conn-ok"); time.sleep(4)
        r = dump(tag + "-after-ok"); print("WGER AFTER OK", texts(r), flush=True)
    if find(r, substr="Use custom server") or find(r, substr="password is too short"):
        raise RuntimeError(f"wger setup gate: still on login ui={texts(r)}")


def do_task(tag, second=False):
    global _goal
    r = dump(tag + "-dashboard"); print("DASH", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    tap_any([], ["Nutrition"], tag + "-nutrition-tab"); time.sleep(3)
    r = dump(tag + "-plans"); print("PLANS", texts(r), flush=True)
    tap_fab(r, tag + "-new-plan")
    r = dump(tag + "-plan-form"); print("PLAN FORM", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if not edits:
        raise RuntimeError(f"plan form: no EditText ui={texts(r)}")
    tap_node(edits[0]); time.sleep(0.8); clear_field(); type_value(PLAN); hide_kb()
    dump(tag + "-plan-filled")
    tap_any([], ["Save"], tag + "-plan-save"); time.sleep(4)
    r = dump(tag + "-plan-detail"); print("PLAN DETAIL", texts(r), flush=True)
    if exact_nodes(r, "An Error Occurred!"):
        # 1.9.0 plan-stats fetch vs server 2.3 (51722955275): plan POST
        # was 201; dismiss and continue to detail behind dialog.
        if exact_nodes(r, "Technical details"):
            tap_any([], ["Technical details"], tag + "-tech"); time.sleep(2)
            r = dump(tag + "-tech-detail")
            print("TECH DETAIL", texts(r), flush=True)
            back(); time.sleep(2)
            r = dump(tag + "-tech-back")
        tap_any([], ["OK"], tag + "-error-ok"); time.sleep(3)
        r = dump(tag + "-plan-detail-ok"); print("PLAN DETAIL OK", texts(r), flush=True)
    if not exact_nodes(r, "Log ingredient to nutrition diary") and not find(r, substr="Other logs"):
        # 1.9.0 addPlan response-parse error vs server 2.3 leaves form
        # (POST was 201, 51724560860): back to list, open created plan.
        for _ in range(3):
            r = dump(tag + "-reopen-back")
            if exact_nodes(r, "Nutritional plans"):
                break
            if exact_nodes(r, "Back"):
                tap_any([], ["Back"], tag + "-back-btn")
            else:
                back()
            time.sleep(3)
        r = dump(tag + "-plans-reopen"); print("PLANS REOPEN", texts(r), flush=True)
        if exact_nodes(r, "An Error Occurred!"):
            tap_any([], ["OK"], tag + "-error-ok2"); time.sleep(2)
            r = dump(tag + "-plans-reopen2")
        hits = [n for n in nodes(r)
                if ((n.get("text") or "").startswith(PLAN)
                    or (n.get("content-desc") or "").startswith(PLAN))
                and "EditText" not in n.get("class", "")]
        if not hits:
            raise RuntimeError(f"plan {PLAN} not in list ui={texts(r)}")
        tap_node(hits[0]); time.sleep(4)
        r = dump(tag + "-plan-detail-reopen")
        print("PLAN DETAIL REOPEN", texts(r), flush=True)
        if exact_nodes(r, "An Error Occurred!"):
            tap_any([], ["OK"], tag + "-error-ok3"); time.sleep(3)
            r = dump(tag + "-plan-detail-reopen-ok")
            print("PLAN DETAIL REOPEN OK", texts(r), flush=True)
    if second:
        # alt route: back to plans list, open plan from list, then log
        back(); time.sleep(2)
        r = dump(tag + "-plans2"); print("PLANS2", texts(r), flush=True)
        hits = [n for n in nodes(r)
                if ((n.get("text") or "").startswith(PLAN)
                    or (n.get("content-desc") or "").startswith(PLAN))
                and "EditText" not in n.get("class", "")]
        if not hits:
            raise RuntimeError(f"plan {PLAN} not in list2 ui={texts(r)}")
        tap_node(hits[0]); time.sleep(3)
        r = dump(tag + "-plan-detail2"); print("PLAN DETAIL2", texts(r), flush=True)
    if exact_nodes(r, "Log ingredient to nutrition diary"):
        tap_any([], ["Log ingredient to nutrition diary"], tag + "-log-ing")
    else:
        tap_fab(r, tag + "-log-ing-fab", rightmost=False)
    time.sleep(3)
    r = dump(tag + "-ing-form"); print("ING FORM", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    vals = [(n.get("text") or "") for n in edits]
    print("ing edits", vals, flush=True)
    # date/time defaults are goal; identify by value shape
    allv = [(n.get("text") or "") for n in nodes(r)]
    date_v = next((v for v in allv if len(v) == 10 and v[4] == "-"), None)
    time_v = next((v for v in vals if len(v) == 5 and v[2] == ":"), None)
    print("goal date/time fields", date_v, time_v, flush=True)
    if date_v and time_v:
        _goal = (date_v, time_v)
    # search field = first EditText
    tap_node(edits[0]); time.sleep(0.8); type_value("Parity576"); time.sleep(4)
    r = dump(tag + "-ing-search"); print("ING SEARCH", texts(r), flush=True)
    hits = [n for n in nodes(r) if ING in (n.get("text") or "")
            or ING in (n.get("content-desc") or "")]
    if not hits:
        hits = [n for n in nodes(r)
                if ("Parity576" in (n.get("text") or "")
                    or "Parity576" in (n.get("content-desc") or ""))
                and "EditText" not in n.get("class", "")]
    if not hits:
        raise RuntimeError(f"ingredient suggestion not found ui={texts(r)}")
    tap_node(hits[0]); time.sleep(3)
    r = dump(tag + "-ing-selected"); print("ING SELECTED", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    vals = [(n.get("text") or "") for n in edits]
    print("ing edits after select", vals, flush=True)
    allv = [(n.get("text") or "") for n in nodes(r)]
    date_v = next((v for v in allv if len(v) == 10 and v[4] == "-"), date_v)
    time_v = next((v for v in vals if len(v) == 5 and v[2] == ":"), time_v)
    if date_v and time_v:
        _goal = (date_v, time_v)
    print("goal locked", _goal, flush=True)
    weight_i = next((i for i, v in enumerate(vals)
                     if v == "" or v.replace(".", "", 1).isdigit()), None)
    # weight field is the empty/numeric one that is not date/time/search
    cands = [i for i, v in enumerate(vals)
             if not (len(v) == 10 and v[4] == "-") and not (len(v) == 5 and v[2] == ":")
             and ING not in v and "Parity576" not in v]
    print("weight cands", cands, flush=True)
    if not cands:
        raise RuntimeError(f"weight field not found vals={vals}")
    tap_node(edits[cands[0]]); time.sleep(0.8); clear_field(); type_value("100"); hide_kb()
    time.sleep(1.5)
    dump(tag + "-before-save")
    tap_any([], ["Save"], tag + "-save"); time.sleep(5)
    dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    pkg = install_discover(apk, tag, PKG)
    set_device_tz(tag)
    launch(pkg, tag)
    wger_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
