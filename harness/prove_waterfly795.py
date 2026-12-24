#!/usr/bin/env python3
"""waterfly-795 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 18 actions.
Bug: switching source to non-default asset empties budget picker; saved
budget_name=null. Fixed 1.3.0 + web save budget 'Parity Monthly Food'.
Anti-workaround: never select budget before switching source, never switch back.
Seed: register first user (CSRF form), PAT via Passport endpoint variants
(explore-lock), API seed accounts/category/budget+limit/tag, delete prior
'Parity D795 weekly shop' transactions each arm. Token kept in memory only."""
import os, sys, time, re, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12300, "com.dreautall.waterflyiii"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
EMAIL = "parity@example.invalid"
_c, _token = None, None

def csrf(html):
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', html) or \
        re.search(r'csrf-token" content="([^"]+)"', html)
    return m.group(1) if m else ""

def auth_client():
    global _c, _token
    if _token:
        return _c
    c = Client(BASE); wait_health(c, "/")
    code, html = c.req("GET", "/register")
    if code == 200 and "_token" in html:
        c.req("POST", "/register", {"_token": csrf(html), "name": USER,
              "email": EMAIL, "password": PASS, "password_confirmation": PASS}, form=True)
    code, html = c.req("GET", "/login")
    c.req("POST", "/login", {"_token": csrf(html), "email": EMAIL, "password": PASS},
          form=True)
    code, html = c.req("GET", "/profile")
    tok = csrf(html)
    for path, body in [("/oauth/personal-access-tokens", {"name": "parity", "scopes": []}),
                       ("/api/v1/oauth/personal-access-tokens", {"name": "parity"})]:
        code, d = c.json("POST", path, body,
                         {"X-CSRF-TOKEN": tok, "Accept": "application/json"})
        if isinstance(d, dict):
            _token = d.get("accessToken") or d.get("access_token") or d.get("token")
        if _token:
            break
    if not _token:
        # waterfly-779 51299170880: passport:client --personal in-container
        # fixes "Personal access client not found" (stdout suppressed).
        import subprocess
        compose = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "..", "cases", "waterfly-795", "docker", "compose.yml")
        for args in (["php", "artisan", "passport:keys", "--no-interaction"],
                     ["php", "artisan", "passport:client", "--personal", "--no-interaction"]):
            try:
                r = subprocess.run(["docker", "compose", "-f", compose, "exec", "-T", "app"] + args,
                                   capture_output=True, text=True, timeout=180)
                print("passport setup", args[2], "rc", r.returncode, flush=True)
            except Exception as e:
                print("passport setup", args[2], "ERR", repr(e), flush=True)
        code, html = c.req("GET", "/profile"); tok = csrf(html)
        code, d = c.json("POST", "/oauth/personal-access-tokens",
                         {"name": "parity", "scopes": []},
                         {"X-CSRF-TOKEN": tok, "Accept": "application/json"})
        print("pat retry", code, flush=True)
        if isinstance(d, dict):
            _t = d.get("accessToken") or d.get("token") or ""
            if isinstance(_t, dict): _t = _t.get("accessToken") or ""
            globals()["_token"] = _t
    if not _token:
        raise RuntimeError("PAT creation failed (explore-lock: profile/OAuth DOM); "
                           "seed gate, do not prove via UI only")
    print("PAT obtained (value not printed)", flush=True)
    _c = Client(BASE); _c.headers["Authorization"] = "Bearer " + _token
    _c.headers["Accept"] = "application/json"
    return _c

def ensure(c, path, key, payload, list_key="name"):
    code, d = c.json("GET", path)
    rows = (d.get("data") or []) if isinstance(d, dict) else []
    for r in rows:
        if (r.get("attributes") or {}).get(list_key) == payload[list_key]:
            return r["id"]
    code, d = c.json("POST", path, payload)
    print("ensure", path, payload[list_key], code, flush=True)
    return ((d.get("data") or {}).get("id")) if isinstance(d, dict) else None

def seed():
    c = auth_client()
    first = datetime.date.today().replace(day=1).isoformat()
    last = (datetime.date.today().replace(day=28) + datetime.timedelta(days=4)) \
        .replace(day=1) - datetime.timedelta(days=1)
    ensure(c, "/api/v1/accounts", "name",
           {"name": "Parity Default Checking", "type": "asset",
            "account_role": "defaultAsset", "currency_code": "USD",
            "opening_balance": "1000", "opening_balance_date": first})
    ensure(c, "/api/v1/accounts", "name",
           {"name": "Parity Cash Wallet", "type": "asset",
            "account_role": "cashWalletAsset", "currency_code": "USD",
            "opening_balance": "500", "opening_balance_date": first})
    ensure(c, "/api/v1/accounts", "name",
           {"name": "Parity Groceries Store", "type": "expense"})
    ensure(c, "/api/v1/categories", "name", {"name": "Parity Food"})
    bid = ensure(c, "/api/v1/budgets", "name", {"name": "Parity Monthly Food"})
    if bid:
        c.json("POST", f"/api/v1/budgets/{bid}/limits",
               {"start": first, "end": last.isoformat(), "amount": "400",
                "currency_code": "USD"})
    ensure(c, "/api/v1/tags", "tag", {"tag": "parity-d-795"}, list_key="tag")
    for _ep in ("accounts", "budgets", "categories"):
        _code, _d = c.json("GET", f"/api/v1/autocomplete/{_ep}?query=Parity")
        print("autocomplete", _ep, _code, _d if isinstance(_d, list) else type(_d), flush=True)
    # reset: delete matching transactions
    code, d = c.json("GET", "/api/v1/transactions?limit=100")
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        splits = (r.get("attributes") or {}).get("transactions") or []
        if any(s.get("description") == "Parity D795 weekly shop" for s in splits):
            c.json("DELETE", f"/api/v1/transactions/{r['id']}")
    return get()

def get():
    c = auth_client()
    code, d = c.json("GET", "/api/v1/transactions?limit=100")
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        for s in (r.get("attributes") or {}).get("transactions") or []:
            if s.get("description") == "Parity D795 weekly shop":
                print("split raw", {k: s.get(k) for k in
                      ("amount", "source_name", "destination_name", "category_name",
                       "budget_id", "budget_name", "tags", "type")}, flush=True)
                return {"budget_name": s.get("budget_name"),
                        "amount": f"{float(s.get('amount') or 0):.2f}",
                        "source_name": s.get("source_name"),
                        "destination_name": s.get("destination_name"),
                        "category_name": s.get("category_name")}
    return {"budget_name": None, "amount": None, "source_name": None,
            "destination_name": None, "category_name": None}

def pick(tag, field_labels, value):
    tap_any([], field_labels, tag + "-open"); time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER", field_labels, texts(r), flush=True)
    tap_any([], [value], tag + "-value"); time.sleep(1.5); dump(tag + "-picked")


def _edits(r):
    return [n for n in nodes(r) if "EditText" in n.get("class", "")]

def _light(name):
    """XML-only dump for polling (dump() also screencaps; heavy + ANR-prone)."""
    import xml.etree.ElementTree as ET
    adb("shell", "uiautomator", "dump", "/sdcard/w.xml"); time.sleep(0.4)
    xml = adb("shell", "cat", "/sdcard/w.xml").stdout
    try:
        open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"),
                          name + ".xml"), "w").write(xml)
    except Exception:
        pass
    try:
        return ET.fromstring(xml)
    except Exception:
        return ET.fromstring("<hierarchy/>")

def _anr_wait(r, tag):
    t = " ".join((n.get("text") or "") for n in nodes(r))
    if "isn't responding" in t and exact_nodes(r, "Wait"):
        print("ANR Wait tapped", tag, flush=True)
        tap_node(exact_nodes(r, "Wait")[0]); time.sleep(6); return True
    return False

def _clear_once():
    """Select-all + ONE delete. Old clear_field sent 160 keyevents, each
    retriggering autocomplete fetches (ANR + type-reset pileup)."""
    adb("shell", "input", "keycombination", "113", "29"); time.sleep(0.4)
    adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(0.8)

def _suggest_nodes(r, val):
    return [n for n in nodes(r)
            if (n.get("content-desc") or "").strip() == val
            or ((n.get("text") or "").strip() == val
                and "EditText" not in n.get("class", ""))]

def _auto(tag, idx, lab, val, query, timeout=45):
    """Deterministic autocomplete selection. Returns True iff the field
    verifiably holds val after tapping the suggestion. Budget idx5 only
    exists when 7 EditTexts are present; with 6 the budget row is absent
    (idx5 would be Notes -- never type into it)."""
    for attempt in range(2):
        hide_kb(); time.sleep(0.8)
        r = dump(tag + f"-probe{attempt}")
        edits = _edits(r)
        print("waterfly795 edits", lab, attempt,
              [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
        if idx >= len(edits) or (lab == "Budget" and len(edits) < 7):
            print("FIELD ABSENT", lab, "edits", len(edits), flush=True)
            return False
        if (edits[idx].get("text") or "") == val:
            print("already selected", lab, val, flush=True); return True
        tap_node(edits[idx]); time.sleep(1)
        if (edits[idx].get("text") or ""):
            _clear_once()
        type_value(query)
        deadline = time.time() + timeout
        retrigger_at = [time.time() + 12, time.time() + 24]
        picked = False
        poll = 0
        while time.time() < deadline:
            time.sleep(2); poll += 1
            r = _light(tag + f"-poll{attempt}-{poll}")
            if _anr_wait(r, tag):
                continue
            sc = _suggest_nodes(r, val)
            if sc:
                print("SUGGESTION", lab, val, "poll", poll, flush=True)
                tap_node(sc[-1]); time.sleep(2); picked = True; break
            if retrigger_at and time.time() >= retrigger_at[0]:
                retrigger_at.pop(0)
                print("retrigger", lab, flush=True)
                adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(0.6)
                type_value(query[-1])
        if not picked:
            print("NO SUGGESTION", lab, val, "attempt", attempt, flush=True)
            # clear typed query so save is not blocked by free text
            _clear_once(); hide_kb(); time.sleep(0.8)
            dump(tag + f"-nosuggest{attempt}")
            continue
        hide_kb(); time.sleep(0.8)
        r = dump(tag + f"-done{attempt}"); edits = _edits(r)
        got = (edits[idx].get("text") or "") if idx < len(edits) else None
        print("VERIFY", lab, "want", val, "got", got,
              "edits", [n.get("text") for n in edits], flush=True)
        if got == val:
            return True
    return False

def _plain(tag, idx, val):
    for attempt in range(2):
        hide_kb(); time.sleep(0.8)
        r = dump(tag + f"-probe{attempt}"); edits = _edits(r)
        if idx >= len(edits):
            print("PLAIN FIELD ABSENT", tag, len(edits), flush=True); return False
        if (edits[idx].get("text") or "") == val:
            return True
        tap_node(edits[idx]); time.sleep(0.8)
        if (edits[idx].get("text") or ""):
            _clear_once()
        type_value(val); hide_kb(); time.sleep(0.8)
        r = dump(tag + f"-done{attempt}"); edits = _edits(r)
        got = (edits[idx].get("text") or "") if idx < len(edits) else None
        print("VERIFY plain", tag, "want", val, "got", got, flush=True)
        if got == val:
            return True
    return False

def do_task(tag, second=False):
    """Issue #795 trigger: source starts on the default asset account
    (budget available), then SWITCH source to Cash Wallet, then try to
    assign budget. Never select budget before the switch.
    Honest actions: add1 + title2 + amount2 + source-default3 + dest3 +
    category3 + switch-source3 + budget3 + save1 = 21."""
    tap_any(["fab", "add"], ["Add transaction", "New transaction", "Add", "+"],
            tag + "-add")
    for i in range(12):
        time.sleep(2); r = _light(tag + f"-formwait{i}")
        if _anr_wait(r, tag):
            continue
        if len(_edits(r)) >= 6:
            break
    hide_kb(); r = dump(tag + "-form")
    print("FORM edits", [n.get("text") for n in _edits(r)], flush=True)
    _plain(tag + "-desc", 0, "Parity D795 weekly shop")
    _plain(tag + "-amount", 1, "42.50")
    if second:
        # alt order: dest/category first, then default source, then switch
        _auto(tag + "-dest", 3, "Destination", "Parity Groceries Store", "Groceries")
        _auto(tag + "-cat", 4, "Category", "Parity Food", "Food")
        _auto(tag + "-source-default", 2, "Source",
              "Parity Default Checking", "Default")
    else:
        _auto(tag + "-source-default", 2, "Source",
              "Parity Default Checking", "Default")
        _auto(tag + "-dest", 3, "Destination", "Parity Groceries Store", "Groceries")
        _auto(tag + "-cat", 4, "Category", "Parity Food", "Food")
    hide_kb(); time.sleep(1)
    r = dump(tag + "-pre-switch")
    print("PRE-SWITCH edits", [n.get("text") for n in _edits(r)], flush=True)
    # THE SWITCH (bug trigger)
    _auto(tag + "-source-switch", 2, "Source", "Parity Cash Wallet", "Cash")
    hide_kb(); time.sleep(1)
    r = dump(tag + "-budget-probe")
    print("BUDGET PROBE edits", [n.get("text") for n in _edits(r)], flush=True)
    ok = _auto(tag + "-budget", 5, "Budget", "Parity Monthly Food",
               "Monthly", timeout=30)
    print("BUDGET SELECTED", ok, flush=True)
    hide_kb(); time.sleep(1)
    r = dump(tag + "-before-save")
    print("BEFORE-SAVE edits", [n.get("text") for n in _edits(r)], flush=True)
    # late suggestion dropdown still open with empty budget field: tap it
    sc = _suggest_nodes(r, "Parity Monthly Food")
    edits = _edits(r)
    if sc and len(edits) >= 7 and not (edits[5].get("text") or ""):
        print("late budget suggestion, tapping", flush=True)
        tap_node(sc[-1]); time.sleep(2); hide_kb()
        r = dump(tag + "-before-save2")
        print("BEFORE-SAVE2 edits", [n.get("text") for n in _edits(r)], flush=True)
    for i in range(3):
        r = _light(tag + f"-save-node{i}")
        if _anr_wait(r, tag):
            continue
        sv = [n for n in nodes(r) if (n.get("content-desc") or "") == "Save"]
        if sv:
            tap_node(sv[0])
        else:
            adb("shell", "input", "tap", "934", "200")
        for j in range(6):
            time.sleep(3)
            r = _light(tag + f"-save-poll{i}-{j}")
            if _anr_wait(r, tag):
                continue
            if not exact_nodes(r, "Add Transaction"):
                break
        print("SAVE TRY", i, "still-form",
              bool(exact_nodes(r, "Add Transaction")), flush=True)
        if not exact_nodes(r, "Add Transaction"):
            break
    time.sleep(3); dump(tag + "-after-save")

def waterfly_setup(tag):
    """51301031232: welcome form = HTTP/HTTPS toggle + URL EditText
    (https:// prefilled) + PAT field below; generic setup spliced
    user/pass into URL. Tap HTTP, fill host:port, scroll, fill PAT
    (in-memory token, never printed), tap Login desc."""
    if not _token:
        raise RuntimeError("waterfly setup gate: PAT not obtained in seed")
    for i in range(30):
        r = dump(tag + f"-setup0-{i}"); print("WATERFLY SETUP UI", texts(r), flush=True)
        if exact_nodes(r, "Wait"):
            tap_node(exact_nodes(r, "Wait")[0]); time.sleep(10); continue
        if texts(r):
            break
        time.sleep(5)
    r = dump(tag + "-setup0")
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "HTTP"):
        tap_any([], ["HTTP"], tag + "-http"); time.sleep(1.5)
    r = dump(tag + "-http-picked"); print("WATERFLY HTTP UI", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if not edits: raise RuntimeError(f"waterfly: no URL field ui={texts(r)}")
    tap_node(edits[0]); time.sleep(0.8); clear_field()
    type_value(f"http://10.0.2.2:{PORT}"); hide_kb(); time.sleep(1)
    r = dump(tag + "-url-filled"); print("WATERFLY URL UI", texts(r), flush=True)
    # PAT field: second EditText, may need scroll
    for attempt in range(3):
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        vals = [(n.get("text") or "") for n in edits]
        print("waterfly edits", [v[:30] for v in vals], flush=True)
        pat_i = next((i for i, v in enumerate(vals) if i > 0 and v != f"http://10.0.2.2:{PORT}"), None)
        if pat_i is not None:
            tap_node(edits[pat_i]); time.sleep(0.8); clear_field()
            for i in range(0, len(_token), 40):
                adb("shell", "input", "text", _token[i:i+40]); time.sleep(0.3)
            print("pat typed len", len(_token), flush=True)
            hide_kb(); break
        swipe("up", tag + f"-pat-scroll{attempt}")
        r = dump(tag + f"-pat-probe{attempt}"); print("WATERFLY PAT UI", texts(r), flush=True)
    else:
        raise RuntimeError(f"waterfly setup gate: PAT field not found ui={texts(r)}")
    r = dump(tag + "-setup-filled"); print("WATERFLY FILLED", texts(r), flush=True)
    cands = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "Login"]
    if not cands:
        swipe("up", tag + "-login-scroll"); r = dump(tag + "-login-probe")
        cands = [n for n in nodes(r) if (n.get("content-desc") or "").strip() == "Login"]
    if not cands: raise RuntimeError(f"waterfly: no Login button ui={texts(r)}")
    tap_node(cands[-1]); time.sleep(8)
    r = dump(tag + "-after-setup"); print("WATERFLY AFTER SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if find(r, substr="Welcome to Waterfly"):
        raise RuntimeError(f"waterfly setup gate: still on welcome ui={texts(r)}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    waterfly_setup(tag)
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
