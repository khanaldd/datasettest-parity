#!/usr/bin/env python3
"""wger-1197 prove. Bug: de locale edit-save of nutrition plan macro goals
multiplies unchanged values x10 (initialValue '2000.0' de-parsed).
Right: only protein 150->160 changes. Seed: register made-up user, delete
Parity1197 plans, one-time setup-powersync-storage. Check:
GET /api/v2/nutritionplan/ goal_* fields. Explore-first dumps every screen."""
import os, sys, time, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

# TWO era-pinned servers (upstream breaking change, evidence in bug.md):
# buggy 1.11 + reporter server 2.6.0-alpha2 :12960 (2.6 stable blocks it
# via min-app-version, explore 51725031875); fixed 2.0 + website on
# server 2.6 stable :12961 (alpha2 lacks allauth app login, 404 in
# explore-fixed 51723678148). Same task/check fields on both.
PORT = 12960
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
COMPOSE = "cases/wger-1197/docker/compose.yml"
PROJECT = []
_fixed_up = False
DESC = "Parity1197"
_tokens = {}
_ps_done = False
_steps = []

def step(label):
    _steps.append(label)
    print(f"AGENT_STEP {len(_steps)} {label}", flush=True)

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403))
    return c

def token():
    """Seed user via manage.py shell (server 2.6 removed /api/v2/register
    + /login; app 1.11 logs in with the DRF API token, fixed/website with
    username+password). Token captured, never printed."""
    if BASE in _tokens:
        return _tokens[BASE]
    client()  # wait healthy
    code = (
        "from django.contrib.auth import get_user_model;"
        "from rest_framework.authtoken.models import Token;"
        f"u,_=get_user_model().objects.get_or_create(username='{USER}',"
        f"defaults={{'email':'{USER}@example.com'}});"
        f"u.set_password('{PASS}');u.is_active=True;u.save();"
        "t,_=Token.objects.get_or_create(user=u);"
        "print('PARITY_TOKEN='+t.key)"
    )
    r = subprocess.run(
        ["docker", "compose", *PROJECT, "-f", COMPOSE,
         "exec", "-T", "web", "./manage.py", "shell", "-c", code],
        capture_output=True, text=True, timeout=300)
    print("seed user shell", r.returncode,
          (r.stderr or "")[-500:], flush=True)
    for line in r.stdout.splitlines():
        if line.startswith("PARITY_TOKEN="):
            _tokens[BASE] = line.split("=", 1)[1].strip()
    if BASE not in _tokens:
        raise RuntimeError("SEED GATE: API token not obtained via shell")
    return _tokens[BASE]

def auth_client():
    c = client(); c.headers["Authorization"] = f"Token {token()}"
    return c

def powersync_setup():
    global _ps_done
    if _ps_done:
        return
    _ps_done = True
    client()  # wait for web healthy (migrations) before manage.py exec
    compose = COMPOSE
    sql = ("DO $$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE "
           "rolname='powersync_storage') THEN CREATE ROLE powersync_storage "
           "LOGIN PASSWORD 'parity-madeup-ps-pass'; END IF; END $$; "
           "ALTER ROLE powersync_storage WITH LOGIN PASSWORD "
           "'parity-madeup-ps-pass'; "
           "CREATE SCHEMA IF NOT EXISTS powersync AUTHORIZATION "
           "powersync_storage; "
           "DO $$ BEGIN IF NOT EXISTS (SELECT FROM pg_publication WHERE "
           "pubname='powersync') THEN CREATE PUBLICATION powersync "
           "FOR ALL TABLES; END IF; END $$;")
    for cmd in (["docker", "compose", *PROJECT, "-f", compose, "exec", "-T", "db",
                 "psql", "-U", "wger", "-d", "wger", "-c", sql],
                ["docker", "compose", *PROJECT, "-f", compose, "exec", "-T", "web",
                 "./manage.py", "setup-powersync-storage"],
                ["docker", "compose", *PROJECT, "-f", compose, "restart", "powersync"]):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            print("PS SETUP", cmd[-1], r.returncode,
                  (r.stdout + r.stderr)[-1500:], flush=True)
        except Exception as e:
            print("PS SETUP fail", cmd, e, flush=True)
    time.sleep(5)

def plans(c=None):
    c = c or auth_client()
    code, out = c.json("GET", "/api/v2/nutritionplan/?limit=50")
    res = out.get("results", []) if isinstance(out, dict) else []
    return [p for p in res if p.get("description") == DESC]

def seed(fixed=False):
    global BASE, APP_URL, COMPOSE, PROJECT, _fixed_up
    if fixed:
        BASE, APP_URL = "http://127.0.0.1:12961", "http://10.0.2.2:12961"
        COMPOSE = "cases/wger-1197/docker/compose-fixed.yml"
        PROJECT = ["-p", "wger1197fixed"]
        if not _fixed_up:
            _fixed_up = True
            r = subprocess.run(["docker", "compose", *PROJECT, "-f", COMPOSE,
                                "up", "-d"], capture_output=True, text=True,
                               timeout=900)
            print("fixed stack up", r.returncode,
                  (r.stdout + r.stderr)[-2000:], flush=True)
        powersync_setup()
    else:
        BASE, APP_URL = "http://127.0.0.1:12960", "http://10.0.2.2:12960"
        COMPOSE = "cases/wger-1197/docker/compose.yml"
        PROJECT = []
    c = auth_client()
    for p in plans(c):
        print("delete plan", p["id"],
              c.req("DELETE", f"/api/v2/nutritionplan/{p['id']}/")[0], flush=True)
    return {"plan": None}

def get():
    ps = plans()
    if not ps:
        print("get: no Parity1197 plan", flush=True)
        return {"description": None, "goal_energy": None, "goal_protein": None,
                "goal_carbohydrates": None, "goal_fat": None}
    p = max(ps, key=lambda x: x["id"])
    out = {"description": p.get("description"),
           "goal_energy": p.get("goal_energy"),
           "goal_protein": p.get("goal_protein"),
           "goal_carbohydrates": p.get("goal_carbohydrates"),
           "goal_fat": p.get("goal_fat")}
    print("get", out, "plan_id", p["id"], flush=True)
    return out

def get_wait(want_protein, timeout=90):
    t0 = time.time(); out = get()
    while time.time() - t0 < timeout:
        if out.get("goal_protein") == want_protein:
            break
        time.sleep(5); out = get()
    return out

def set_locale_de(tag):
    for args in (["shell", "cmd", "locale", "set-app-locales",
                  "de.wger.flutter", "--locales", "de-DE"],
                 ["shell", "settings", "put", "system", "system_locales", "de-DE"],
                 ["shell", "setprop", "persist.sys.locale", "de-DE"],
                 ["shell", "setprop", "persist.sys.language", "de"],
                 ["shell", "setprop", "persist.sys.country", "DE"]):
        r = adb(*args)
        print("locale", args[1:3], r.returncode, (r.stdout + r.stderr)[:300],
              flush=True)
    print("locale get-app-locales",
          adb("shell", "cmd", "locale", "get-app-locales",
              "de.wger.flutter").stdout, flush=True)

CUSTOM = ["Verwende Benutzerdefinierten Server", "Use custom server",
          "Self-hosted", "Selbst gehostet"]
LOGIN = ["Anmelden", "Log in", "Login"]

def wger_setup(tag, use_api_token=False):
    r = dump(tag + "-setup0"); print("WGER SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    # Intermittent app error dialog on launch (full 51764874721 buggy-2)
    for i in range(3):
        if "Es ist ein Fehler aufgetreten" not in str(texts(r)):
            break
        print("setup error dialog, tapping OK", i, flush=True)
        try_tap([], ["OK"], tag + f"-setup-error-ok{i}")
        time.sleep(3); r = dump(tag + f"-setup-retry{i}")
        print("WGER SETUP RETRY", texts(r), flush=True)
    if exact_nodes(r, "ADVANCED"):
        step("tap ADVANCED")
        tap_any([], ["ADVANCED"], tag + "-advanced"); time.sleep(2)
        r = dump(tag + "-advanced-open")
        print("WGER ADVANCED UI", texts(r), flush=True)
        sh = [n for n in nodes(r)
              if (n.get("content-desc") or "").startswith("Self-hosted")]
        if sh:
            step("tap Self-hosted"); tap_node(sh[0]); time.sleep(2)
            r = dump(tag + "-selfhosted")
            print("WGER SELFHOSTED UI", texts(r), flush=True)
            es = edits_of(r)
            print("selfhosted edits", [(n.get("text"), n.get("content-desc"))
                                       for n in es], flush=True)
            srv = next((n for n in es if "wger.de" in (n.get("text") or "")
                        or (n.get("text") or "").startswith("http")), None)
            if srv is not None and (srv.get("text") or "") != APP_URL:
                step("type server URL")
                tap_node(srv); time.sleep(0.8); clear_field()
                type_value(APP_URL); hide_kb(); time.sleep(1)
            r = dump(tag + "-selfhosted-filled")
            print("WGER SELFHOSTED FILLED", texts(r), flush=True)
            step("tap Close (advanced)")
            cn = [n for n in nodes(r)
                  if (n.get("content-desc") or "").strip()
                  in ("Schließen", "Close", "Fertig", "Done")]
            if cn:
                tap_node(cn[0])
            else:
                adb("shell", "input", "keyevent", "4")
            time.sleep(2)
            r = dump(tag + "-advanced-closed")
            print("WGER ADVANCED CLOSED", texts(r), flush=True)
            if "Self-hosted" in str(texts(r)):
                adb("shell", "input", "keyevent", "4"); time.sleep(2)
                r = dump(tag + "-advanced-closed2")
                print("WGER ADVANCED CLOSED2", texts(r), flush=True)
    for lab in CUSTOM:
        if exact_nodes(r, lab):
            step(f"tap {lab}")
            tap_any([], [lab], tag + "-custom"); time.sleep(2); break
    if use_api_token:
        r = dump(tag + "-token-toggle-probe")
        print("WGER TOKEN TOGGLE UI", texts(r), flush=True)
        if try_tap([], ["API Token benutzen", "Use API Token"],
                   tag + "-use-token"):
            step("tap Use API Token"); time.sleep(2)
    for attempt in range(8):
        r = dump(tag + f"-form{attempt}"); print("WGER FORM", texts(r), flush=True)
        if "Es ist ein Fehler aufgetreten" in str(texts(r)):
            print("form error dialog, tapping OK", attempt, flush=True)
            adb("shell", "input", "tap", "824", "1653"); time.sleep(2)
            r2 = dump(tag + f"-form-error-after{attempt}")
            if "Es ist ein Fehler aufgetreten" in str(texts(r2)):
                adb("shell", "input", "keyevent", "4"); time.sleep(2)
            continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        vals = [(n.get("text") or "") for n in edits]
        print("wger edits", vals,
              [(n.get("content-desc")) for n in edits], flush=True)
        server_i = next((i for i, v in enumerate(vals)
                         if "wger.de" in v or v.startswith("http")), None)
        if server_i is not None and vals[server_i] != APP_URL:
            step("type server URL")
            tap_node(edits[server_i]); time.sleep(0.8); clear_field()
            type_value(APP_URL); hide_kb(); continue
        others = [i for i in range(len(edits)) if i != server_i]
        if use_api_token:
            if any(v == token() or (v and set(v) <= {"\u2022", "*"}
                                    and len(v) >= 20) for v in vals):
                break
            if others:
                step("type API token")
                tap_node(edits[others[0]]); time.sleep(0.8); clear_field()
                type_value(token()); hide_kb(); continue
            swipe("up", tag + "-token-scroll"); continue
        done_user = any(v == USER for v in vals)
        done_pass = any(v and set(v) <= {"\u2022", "*"} for v in vals)
        if server_i is None and attempt == 0:
            # 2.0 login may hide server field behind Self-hosted tap above;
            # if still absent, scroll to reveal it.
            swipe("up", tag + "-form-scroll0"); continue
        if not done_user and others:
            step("type username")
            tap_node(edits[others[0]]); time.sleep(0.8); clear_field()
            type_value(USER); hide_kb(); continue
        if not done_pass and len(others) > 1:
            step("type password")
            tap_node(edits[others[1]]); time.sleep(0.8); clear_field()
            type_value(PASS); hide_kb(); continue
        if not done_pass:
            swipe("up", tag + "-form-scroll"); continue
        break
    hide_kb(); r = dump(tag + "-setup-filled")
    print("WGER FILLED", texts(r), flush=True)
    cands = [n for n in nodes(r)
             if (n.get("content-desc") or "").strip() in LOGIN
             or (n.get("text") or "").strip() in LOGIN]
    if not cands:
        raise RuntimeError(f"wger setup: no login button ui={texts(r)}")
    cands.sort(key=lambda n: center(n)[1])
    step("tap login"); tap_node(cands[-1]); time.sleep(8)
    for i in range(8):
        r = dump(tag + f"-after-setup{i}")
        print("WGER AFTER SETUP", texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
        t = str(texts(r))
        if "Ernährung" in t or "Nutrition" in t or "Übersicht" in t \
                or "Dashboard" in t:
            break
        if any(k in t for k in ("Couldn't connect", "Verbindung zum Server",
                                "Server update", "Server-Update",
                                "Server Configuration",
                                "Serverkonfigurationsproblem")):
            if try_tap([], ["OK"], tag + "-conn-ok"):
                time.sleep(4); continue
        time.sleep(5)
    if find(r, substr="Benutzername") and find(r, substr="Passwort"):
        raise RuntimeError(f"wger setup gate: still on login ui={texts(r)}")

def edits_of(r):
    es = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    es.sort(key=lambda n: center(n)[1])
    return es

def fill_edit(node, val, label):
    step(f"type {label}={val}")
    tap_node(node); time.sleep(0.8); clear_field(); type_value(val)
    hide_kb(); time.sleep(0.8)

def tap_label(labels, tag, label=None):
    step(label or f"tap {labels[0]}")
    return tap_any([], labels, tag)

def do_task(tag, second=False):
    r = dump(tag + "-dashboard"); print("WGER DASH", texts(r), flush=True)
    # Nutrition bottom-nav tab
    cands = [n for n in nodes(r)
             if ("Ernährung\nTab" in (n.get("content-desc") or "")
                 or "Nutrition\nTab" in (n.get("content-desc") or ""))]
    if cands:
        step("tap Nutrition tab"); tap_node(cands[0])
    else:
        tap_label(["Ernährung", "Nutrition"], tag + "-nutrition-tab",
                  "tap Nutrition tab")
    time.sleep(3); r = dump(tag + "-nutrition")
    print("WGER NUTRITION", texts(r), flush=True)
    # Add plan: FAB / new-plan labels
    if not try_tap([], ["Neuer Ernährungsplan", "New nutritional plan",
                        "Ernährungsplan hinzufügen", "Add nutritional plan"],
                   tag + "-add-plan"):
        # FAB is usually bottom-right unlabeled button
        step("tap add-plan FAB")
        adb("shell", "input", "tap", "970", "2050"); time.sleep(2)
    else:
        step("tap add plan")
    time.sleep(3); r = dump(tag + "-plan-form")
    print("WGER PLAN FORM", texts(r), flush=True)
    print("plan form edits", [(n.get("text"), n.get("content-desc"))
                              for n in edits_of(r)], flush=True)
    # Goal type dropdown FIRST (selecting it rebuilds the form and would
    # clear a description typed before it): Von Mahlzeiten -> Normal
    if try_tap([], ["Von Mahlzeiten", "From meals"], tag + "-goal-type"):
        step("tap goal-type dropdown"); time.sleep(2)
        r = dump(tag + "-goal-type-open")
        print("WGER GOAL TYPE", texts(r), flush=True)
        tap_label(["Normal", "Basic"], tag + "-goal-basic",
                  "select Basic goal type")
        time.sleep(2)
    # Description = first EditText
    r = dump(tag + "-plan-form2"); print("WGER PLAN FORM2", texts(r), flush=True)
    es = edits_of(r)
    if not es:
        raise RuntimeError(f"plan form: no EditText ui={texts(r)}")
    fill_edit(es[0], DESC, "description")
    # Macro fields: scroll to reveal, fill last-4 EditTexts in order.
    vals = [("2000", "energy"), ("150", "protein"),
            ("250", "carbohydrates"), ("70", "fat")]
    for val, name in vals:
        for attempt in range(4):
            r = dump(tag + f"-macro-{name}-{attempt}")
            es = edits_of(r)
            print(f"macro {name} edits",
                  [(n.get("text"), n.get("content-desc")) for n in es],
                  flush=True)
            # edits = [description, energy, protein, carbs, fat]
            # (start/end dates are read-only Views, not EditTexts)
            macros = es[1:5] if len(es) >= 5 else []
            idx = [v[1] for v in vals].index(name)
            if len(macros) > idx and not (macros[idx].get("text") or ""):
                fill_edit(macros[idx], val, name); break
            if len(macros) > idx and (macros[idx].get("text") or "") == val:
                break
            swipe("up", tag + f"-macro-scroll-{name}")
        else:
            raise RuntimeError(f"macro field {name} not filled")
    r = dump(tag + "-before-create-save")
    print("WGER BEFORE CREATE SAVE", texts(r), flush=True)
    tap_label(["Speichern", "Save"], tag + "-create-save", "tap Save (create)")
    time.sleep(6); r = dump(tag + "-after-create")
    print("WGER AFTER CREATE", texts(r), flush=True)
    print("after create api", get(), flush=True)
    # Edit twice from plan detail. First edit-save assigns parsed doubles
    # to the local plan (onSave: (double v) => plan.goalX = v); reopening
    # the form then populates initialValue double.toString() = '2000.0',
    # which de NumberFormat parses as 20000 (buggy). A plan fetched fresh
    # from the server has int goals ('2000', no bug) - explore 51726477389.
    edits = [(None, None), (None, None)] if second else \
        [("150", "160"), ("160", "170")]
    for round_no, (old, new_val) in enumerate(edits, 1):
        r = dump(tag + f"-detail-r{round_no}")
        print("WGER DETAIL", round_no, texts(r), flush=True)
        # Fixed 2.0 create/edit returns to plan list; open the plan card.
        card = [n for n in nodes(r)
                if (n.get("content-desc") or "").startswith(DESC)]
        if card and exact_nodes(r, "Ernährungspläne"):
            step("tap plan Parity1197"); tap_node(card[0]); time.sleep(3)
            r = dump(tag + f"-plan-detail-r{round_no}")
            print("WGER PLAN DETAIL", round_no, texts(r), flush=True)
        if try_tap([], ["Bearbeiten", "Edit"], tag + f"-edit-r{round_no}"):
            step("tap Edit")
        else:
            step("tap overflow menu")
            adb("shell", "input", "tap", "1010", "180"); time.sleep(2)
            r = dump(tag + f"-overflow-r{round_no}")
            print("WGER OVERFLOW", round_no, texts(r), flush=True)
            tap_label(["Bearbeiten", "Edit"], tag + f"-edit2-r{round_no}",
                      "tap Edit")
        time.sleep(3); r = dump(tag + f"-edit-form-r{round_no}")
        print("WGER EDIT FORM", round_no, texts(r), flush=True)
        print("edit edits", round_no,
              [(n.get("text"), n.get("content-desc")) for n in edits_of(r)],
              flush=True)
        if new_val is not None:
            for attempt in range(4):
                r = dump(tag + f"-edit-protein-r{round_no}-{attempt}")
                es = edits_of(r)
                print("edit protein edits", round_no,
                      [(n.get("text"), n.get("content-desc")) for n in es],
                      flush=True)
                tgt = next((n for n in es
                            if (n.get("text") or "").strip() in
                            (old, old + ".0", old + ",0")), None)
                if tgt is not None:
                    step(f"type protein={new_val}")
                    tap_node(tgt); time.sleep(0.8)
                    # Delete only the old digits (clear_field's 120 DELs
                    # crash the form on empty parse, full 51757969214;
                    # ctrl-a does not replace in 2.0, 51729980625)
                    adb("shell", "input", "keyevent", "123")
                    for _ in range(len(old) + 2):
                        adb("shell", "input", "keyevent", "67")
                    time.sleep(0.4)
                    type_value(new_val); hide_kb()
                    time.sleep(0.8)
                    break
                swipe("up", tag + f"-edit-scroll-r{round_no}")
            else:
                raise RuntimeError("protein field not found in edit form")
        r = dump(tag + f"-before-edit-save-r{round_no}")
        print("WGER BEFORE EDIT SAVE", round_no, texts(r), flush=True)
        for attempt in range(4):
            r = dump(tag + f"-edit-save-probe-r{round_no}-{attempt}")
            if exact_nodes(r, "Speichern") or exact_nodes(r, "Save"):
                break
            swipe("up", tag + f"-edit-save-scroll-r{round_no}")
        tap_label(["Speichern", "Save"], tag + f"-edit-save-r{round_no}",
                  "tap Save (edit)")
        time.sleep(6); dump(tag + f"-after-edit-save-r{round_no}")
        print("after edit api", round_no, get(), flush=True)

def arm(apk, tag, second=False):
    global _steps; _steps = []
    before = seed(fixed="fixed" in tag)
    print(tag, "before", before, "base", BASE, flush=True)
    pkg = install_discover(apk, tag, "de.wger.flutter")
    set_locale_de(tag)
    launch(pkg, tag)
    wger_setup(tag, use_api_token=not tag.startswith("fixed") and "explore-fixed" not in tag); time.sleep(4); dump(tag + "-ready")
    do_task(tag, second=second)
    after = get_wait(1500 if second else 170)
    print(tag, "after", after, "steps", len(_steps), _steps, flush=True)
    return {"tag": tag, "before": before, "after": after,
            "steps": len(_steps), "step_list": list(_steps)}

if __name__ == "__main__":
    run_main(arm)
