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

def _auto(tag, idx, lab, val):
    r = dump(tag + "-probe"); edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("waterfly795 edits", lab, [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
    if idx >= len(edits):
        adb("shell", "input", "swipe", "540", "1600", "540", "500", "700"); time.sleep(1.2)
        r = dump(tag + "-probe2"); edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    tap_node(edits[idx]); time.sleep(1); clear_field()
    type_value(val.split()[0]); time.sleep(5)
    r = dump(tag + "-suggest"); print("SUGGEST", lab, texts(r), flush=True)
    def cands(rr):
        return [n for n in nodes(rr) if (n.get("content-desc") or "").strip() == val
                or ((n.get("text") or "").strip() == val and "EditText" not in n.get("class", ""))]
    sc = cands(r)
    if not sc:
        adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(5)
        r = dump(tag + "-suggest-del"); sc = cands(r)
    if sc:
        tap_node(sc[-1]); time.sleep(1.5)
    else:
        print("no suggestion", lab, val, flush=True)
        tap_node(edits[idx]); time.sleep(0.8); clear_field(); type_value(val); time.sleep(3)
        r = dump(tag + "-suggest-full"); sc = cands(r)
        print("full suggest", lab, sc, flush=True)
        if sc: tap_node(sc[-1]); time.sleep(1.5)
    hide_kb(); time.sleep(0.8); dump(tag + "-done")

def do_task(tag, second=False):
    tap_any(["fab", "add"], ["Add transaction", "New transaction", "Add", "+"], tag + "-add")
    time.sleep(2); hide_kb(); r = dump(tag + "-form"); print("FORM", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    tap_node(edits[0]); time.sleep(0.8); clear_field(); type_value("Parity D795 weekly shop"); hide_kb()
    r = dump(tag + "-desc-done")
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    amt = next((n for n in edits if (n.get("text") or "") != "Parity D795 weekly shop"), None)
    tap_node(amt); time.sleep(0.8); clear_field(); type_value("42.50"); hide_kb()
    dump(tag + "-amount-done")
    # positional: [title, amount, source, destination, category, tags...]
    # source switch FIRST (bug trigger), budget after; never budget first.
    if second:
        _auto(tag + "-dest", 3, "Destination", "Parity Groceries Store")
        _auto(tag + "-cat", 4, "Category", "Parity Food")
    _auto(tag + "-source", 2, "Source", "Parity Cash Wallet")
    if not second:
        _auto(tag + "-dest", 3, "Destination", "Parity Groceries Store")
        _auto(tag + "-cat", 4, "Category", "Parity Food")
    # Budget row between Category and Tags; buggy: row absent/empty after source switch
    hide_kb(); time.sleep(1)
    r = dump(tag + "-budget-probe"); print("BUDGET PROBE", texts(r), flush=True)
    # tap Budget row coord if present in screenshot layout (below Category)
    # Only tap Budget if its node is actually present; in buggy the row is
    # absent and category+190 hits Tags, opening a dialog that blocks Save.
    bud = [n for n in nodes(r) if (n.get("text") or "") == "Budget"]
    print("budget nodes", bud, flush=True)
    if bud:
        tap_node(bud[0]); time.sleep(2)
        r = dump(tag + "-budget-picker"); print("BUDGET PICKER", texts(r), flush=True)
        if exact_nodes(r, "Parity Monthly Food"):
            try_tap([], ["Parity Monthly Food"], tag + "-budget-pick"); time.sleep(1.5)
        else:
            # picker may be a search field: type budget name
            ets=[n for n in nodes(r) if "EditText" in n.get("class","")]
            if ets:
                tap_node(ets[0]); time.sleep(0.8); type_value("Parity"); time.sleep(3)
                r = dump(tag + "-budget-search"); print("BUDGET SEARCH", texts(r), flush=True)
                if exact_nodes(r, "Parity Monthly Food"):
                    try_tap([], ["Parity Monthly Food"], tag + "-budget-pick2"); time.sleep(1.5)
        # close any Select tags / dialog left open
        r = dump(tag + "-budget-close")
        if exact_nodes(r, "Select tags"):
            try_tap([], ["Cancel"], tag + "-tags-cancel"); time.sleep(1)
        hide_kb(); time.sleep(1)
    else:
        print("budget row absent (buggy expected)", flush=True)
    dump(tag + "-budget-done")
    dump(tag + "-before-save")
    for _ in range(3):
        adb("shell", "input", "swipe", "540", "500", "540", "1700", "700"); time.sleep(1)
    r = dump(tag + "-save-probe"); print("SAVE PROBE", texts(r), flush=True)
    for i in range(3):
        r = dump(tag + f"-save-node{i}")
        sv = [n for n in nodes(r) if (n.get("content-desc") or "") == "Save"]
        if sv: tap_node(sv[0])
        else: adb("shell", "input", "tap", "934", "200")
        time.sleep(3)
        r = dump(tag + f"-save-try{i}"); print("SAVE TRY", texts(r)[:15], flush=True)
        if not exact_nodes(r, "Add Transaction"):
            break
    time.sleep(4); dump(tag + "-after-save")

def waterfly_setup(tag):
    """51301031232: welcome form = HTTP/HTTPS toggle + URL EditText
    (https:// prefilled) + PAT field below; generic setup spliced
    user/pass into URL. Tap HTTP, fill host:port, scroll, fill PAT
    (in-memory token, never printed), tap Login desc."""
    if not _token:
        raise RuntimeError("waterfly setup gate: PAT not obtained in seed")
    for i in range(12):
        r = dump(tag + f"-setup0-{i}"); print("WATERFLY SETUP UI", texts(r), flush=True)
        if exact_nodes(r, "Wait"):
            adb("shell", "input", "tap", "540", "1430"); time.sleep(10); continue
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
