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
    for _ep, _q in (("accounts", "Parity"), ("budgets", "Parity"),
                    ("budgets", "Parity%20M"), ("budgets", "Monthly"),
                    ("categories", "Parity")):
        _code, _d = c.json("GET", f"/api/v1/autocomplete/{_ep}?query={_q}")
        print("autocomplete", _ep, _q, _code,
              [x.get("name") for x in _d] if isinstance(_d, list) else type(_d),
              flush=True)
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
    if "Launcher isn't responding" in t and exact_nodes(r, "Close app"):
        # explore 51542697288: launcher ANR, Wait never recovered, app
        # never foregrounded. Close launcher, relaunch app.
        print("LAUNCHER ANR Close app + relaunch", tag, flush=True)
        tap_node(exact_nodes(r, "Close app")[0]); time.sleep(3)
        adb("shell", "monkey", "-p", PKG, "-c",
            "android.intent.category.LAUNCHER", "1"); time.sleep(6)
        return True
    if "isn't responding" in t and exact_nodes(r, "Wait"):
        print("ANR Wait tapped", tag, flush=True)
        tap_node(exact_nodes(r, "Wait")[0]); time.sleep(6); return True
    return False

def _clear_once(n=40):
    """DEL x (known length+5) in one shell call. Select-all+DEL does not
    work in these Flutter fields (explore-fixed 51539492550: only last
    char deleted); 160-keyevent clear_field is the ANR pileup to avoid."""
    dels = "; ".join(["input keyevent 67"] * (n + 5))
    adb("shell", f"input keyevent 123; {dels}"); time.sleep(1)

def _suggest_nodes(r, val):
    return [n for n in nodes(r)
            if (n.get("content-desc") or "").strip() == val
            or ((n.get("text") or "").strip() == val
                and "EditText" not in n.get("class", ""))]


def _bounds(n):
    import re as _re
    m = _re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds") or "")
    return tuple(map(int, m.groups())) if m else (0, 0, 0, 0)

def _tap_suggest(r, idx, val):
    sc = _suggest_nodes(r, val)
    if not sc:
        return False
    n = sc[-1]; x1, y1, x2, y2 = _bounds(n)
    x, y = (x1 + x2) // 2, (y1 + y2) // 2
    edits = _edits(r)
    if idx < len(edits):
        fx1, fy1, fx2, fy2 = _bounds(edits[idx])
        if y1 < fy2:
            # Node bounds overlap the field (budget: item is drawn below
            # the field but semantics bounds sit inside it; centre tap
            # refocuses the field, explore-fixed 51542707531).
            y = fy2 + max(30, (y2 - y1) // 2)
    print("tap suggestion", val, "at", x, y, "bounds", n.get("bounds"),
          flush=True)
    adb("shell", "input", "tap", str(x), str(y)); time.sleep(2)
    return True

def _verify(tag, idx, val):
    hide_kb(); time.sleep(0.8)
    r = dump(tag + "-verify"); edits = _edits(r)
    got = (edits[idx].get("text") or "") if idx < len(edits) else None
    print("VERIFY", tag, "want", val, "got", got,
          "edits", [n.get("text") for n in edits], flush=True)
    return got == val

def _auto(tag, idx, lab, val, query, timeout=30, type_only=False):
    """Deterministic selection: tap field -> empty-query dropdown ->
    hide keyboard -> tap exact option (adjusted coords). Typing the
    prefix query is only a fallback. Budget idx5 exists only with 7
    EditTexts; with 6 the budget row is absent (idx5 = Notes)."""
    for attempt in range(2):
        hide_kb(); time.sleep(0.8)
        r = dump(tag + f"-probe{attempt}"); edits = _edits(r)
        print("waterfly795 edits", lab, attempt,
              [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
        if idx >= len(edits) or (lab == "Budget" and len(edits) < 7):
            print("FIELD ABSENT", lab, "edits", len(edits), flush=True)
            return False
        if (edits[idx].get("text") or "") == val:
            print("already selected", lab, val, flush=True); return True
        tap_node(edits[idx]); time.sleep(2)
        cur = edits[idx].get("text") or ""
        if cur:
            _clear_once(len(cur)); time.sleep(1)
        if type_only:
            type_value(query)
            deadline = time.time() + timeout; poll = 0
            while time.time() < deadline:
                time.sleep(2); poll += 1
                r = _light(tag + f"-tpoll{attempt}-{poll}")
                if _anr_wait(r, tag):
                    continue
                if _suggest_nodes(r, val):
                    print("TYPED SUGGESTION poll", lab, poll, flush=True)
                    if _tap_suggest(r, idx, val) and _verify(tag, idx, val):
                        return True
                    break
                if poll == 6:
                    hide_kb(); time.sleep(1)
                    r = dump(tag + f"-tdropdown{attempt}")
                    print("TYPED DROPDOWN", lab,
                          [n.get("content-desc") for n in nodes(r)
                           if (n.get("content-desc") or "").startswith("Parity")],
                          flush=True)
                    if _tap_suggest(r, idx, val) and _verify(tag, idx, val):
                        return True
                    edits = _edits(r)
                    if idx < len(edits):
                        tap_node(edits[idx]); time.sleep(1)
            print("TYPED NO SELECTION", lab, attempt, flush=True)
            r = _light(tag + f"-tcleanup{attempt}"); edits = _edits(r)
            if idx < len(edits) and (edits[idx].get("text") or "") not in ("", val):
                tap_node(edits[idx]); time.sleep(0.8)
                _clear_once(len(edits[idx].get("text") or "") + 10)
            hide_kb(); time.sleep(0.8); dump(tag + f"-tnosuggest{attempt}")
            continue
        # phase 1: empty-query dropdown
        hide_kb(); time.sleep(1)
        r = dump(tag + f"-dropdown{attempt}")
        print("DROPDOWN", lab, [n.get("content-desc") for n in nodes(r)
              if (n.get("content-desc") or "").startswith("Parity")],
              flush=True)
        if _anr_wait(r, tag):
            continue
        if _tap_suggest(r, idx, val) and _verify(tag, idx, val):
            return True
        # phase 2: type prefix query, poll, then hide-kb dropdown
        r = _light(tag + f"-retype{attempt}"); edits = _edits(r)
        if idx < len(edits):
            tap_node(edits[idx]); time.sleep(1)
            cur = edits[idx].get("text") or ""
            if cur and cur != query:
                _clear_once(len(cur))
            if cur != query:
                type_value(query)
        deadline = time.time() + timeout
        poll = 0
        while time.time() < deadline:
            time.sleep(2); poll += 1
            r = _light(tag + f"-poll{attempt}-{poll}")
            if _anr_wait(r, tag):
                continue
            if _suggest_nodes(r, val):
                print("SUGGESTION poll", lab, poll, flush=True)
                if _tap_suggest(r, idx, val) and _verify(tag, idx, val):
                    return True
                break
            if poll == 6:
                hide_kb(); time.sleep(1)
                r = dump(tag + f"-dropdown2-{attempt}")
                if _tap_suggest(r, idx, val) and _verify(tag, idx, val):
                    return True
                # re-focus for remaining poll time
                edits = _edits(r)
                if idx < len(edits):
                    tap_node(edits[idx]); time.sleep(1)
        print("NO SELECTION", lab, val, "attempt", attempt, flush=True)
        r = _light(tag + f"-cleanup{attempt}"); edits = _edits(r)
        if idx < len(edits) and (edits[idx].get("text") or "") not in ("", val):
            tap_node(edits[idx]); time.sleep(0.8)
            _clear_once(len(edits[idx].get("text") or "") + 10)
        hide_kb(); time.sleep(0.8); dump(tag + f"-nosuggest{attempt}")
    return False

def _plain(tag, idx, val):
    """Old proven sequence (51480288308 desc/amount always landed):
    tap, clear_field, type, hide_kb. Verify-retry spliced the title
    autocomplete suggestion into the field (51539492550)."""
    hide_kb(); time.sleep(0.8)
    r = dump(tag + "-probe"); edits = _edits(r)
    print("plain", tag, [n.get("text") for n in edits], flush=True)
    tap_node(edits[idx]); time.sleep(0.8); clear_field()
    type_value(val); hide_kb(); time.sleep(0.8)
    r = dump(tag + "-done")
    print("plain done", tag, [n.get("text") for n in _edits(r)], flush=True)
    return True


def _account_entry(tag):
    """Open Add Transaction from the default account screen so source is
    pre-configured/prefilled (issue #795 steps), if navigation allows."""
    r = dump(tag + "-nav-probe")
    print("NAV UI", texts(r)[:20], flush=True)
    if exact_nodes(r, "Open navigation menu"):
        tap_node(exact_nodes(r, "Open navigation menu")[0]); time.sleep(2)
        r = dump(tag + "-menu")
        print("MENU UI", texts(r), flush=True)
        for lab in ("Accounts", "Asset accounts", "Account"):
            hit = [n for n in nodes(r)
                   if (n.get("content-desc") or "").startswith(lab)]
            if hit:
                tap_node(hit[0]); time.sleep(3); break
        r = dump(tag + "-accounts")
        print("ACCOUNTS UI", texts(r), flush=True)
    else:
        r = dump(tag + "-accounts")
    acct = [n for n in nodes(r)
            if (n.get("content-desc") or "").startswith("Parity Default Checking")]
    if acct:
        tap_node(acct[0]); time.sleep(3)
        r = dump(tag + "-account-detail")
        print("ACCOUNT DETAIL UI", texts(r)[:25], flush=True)
        add = [n for n in nodes(r)
               if (n.get("content-desc") or "").startswith("Add Transaction")]
        if add:
            tap_node(add[0]); time.sleep(3)
            return True
    print("ACCOUNT ENTRY FAILED", flush=True)
    adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
    return False

def _settings_default_entry(tag):
    """Faithful #795 precondition: pre-configure default source account
    in app Settings, then open Add Transaction from Dashboard (NOT via
    account detail, which sets tx type and bypasses the bug: explore
    51561805876 buggy saved budget right, 7 edits throughout).
    Defensive: dump every settings screen, never raise."""
    try:
        r = dump(tag + "-set-nav")
        if exact_nodes(r, "Open navigation menu"):
            tap_node(exact_nodes(r, "Open navigation menu")[0]); time.sleep(2)
            r = dump(tag + "-set-menu")
            hit = [n for n in nodes(r)
                   if (n.get("content-desc") or "").startswith("Settings")]
            if not hit:
                print("SETTINGS tab absent", texts(r), flush=True); return False
            tap_node(hit[0]); time.sleep(3)
        for scr in range(5):
            r = dump(tag + f"-settings{scr}")
            print("SETTINGS UI", scr, texts(r), flush=True)
            cand = [n for n in nodes(r)
                    if "default" in ((n.get("content-desc") or "") +
                                     (n.get("text") or "")).lower()
                    and "account" in ((n.get("content-desc") or "") +
                                      (n.get("text") or "")).lower()]
            if cand:
                print("DEFAULT ACCOUNT ROW", texts(r), flush=True)
                tap_node(cand[0]); time.sleep(2)
                r = dump(tag + "-settings-picker")
                print("SETTINGS PICKER UI", texts(r), flush=True)
                acct = [n for n in nodes(r)
                        if "Parity Default Checking" in
                        ((n.get("content-desc") or "") + (n.get("text") or ""))]
                if acct:
                    tap_node(acct[0]); time.sleep(2)
                    r = dump(tag + "-settings-picked")
                    print("SETTINGS PICKED UI", texts(r), flush=True)
                    break
                print("DEFAULT PICKER no account row", flush=True)
                return False
            swipe("up", tag + f"-settings-scroll{scr}")
        else:
            print("SETTINGS no default-account row found", flush=True)
            return False
        # back to Dashboard, then FAB Add Transaction
        for i in range(3):
            r = dump(tag + f"-set-back{i}")
            if exact_nodes(r, "Open navigation menu"):
                tap_node(exact_nodes(r, "Open navigation menu")[0]); time.sleep(2)
                r = dump(tag + "-set-menu2")
                hit = [n for n in nodes(r)
                       if (n.get("content-desc") or "").startswith("Dashboard")]
                if hit:
                    tap_node(hit[0]); time.sleep(3); break
            adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
        r = dump(tag + "-dashboard")
        print("DASHBOARD UI", texts(r)[:25], flush=True)
        add = [n for n in nodes(r)
               if (n.get("content-desc") or "").startswith("Add Transaction")]
        if add:
            tap_node(add[0]); time.sleep(3)
            print("ENTRY settings-default+dashboard", flush=True)
            return True
        print("DASHBOARD Add Transaction absent", flush=True)
        return False
    except Exception as e:
        print("SETTINGS ENTRY ERR", repr(e), flush=True)
        return False

# CONTINUE-8C rerun marker: run 51734007652 cancelled, stuck in Tools
# apt-get step 22min before any case code ran (runner flake).
def _budget_tap_only(tag):
    """CONTINUE-8C faithful #795: maintainer 2026-06-05 said after
    switching source the budget autocomplete's initial list does not
    pop up; typing a letter is the workaround. So tap the budget
    field and select from the initial list only, never type."""
    hide_kb(); time.sleep(1)
    r = dump(tag + "-budget-tap-probe"); edits = _edits(r)
    print("BUDGET TAP-ONLY edits", [n.get("text") for n in edits], flush=True)
    if len(edits) < 7:
        print("BUDGET TAP-ONLY field absent edits", len(edits), flush=True)
        return False
    if (edits[5].get("text") or "") == "Parity Monthly Food":
        return True
    tap_node(edits[5]); time.sleep(2); hide_kb(); time.sleep(1)
    r = dump(tag + "-budget-tap-dropdown")
    print("BUDGET TAP-ONLY DROPDOWN",
          [n.get("content-desc") for n in nodes(r)
           if (n.get("content-desc") or "").startswith("Parity")], flush=True)
    if _tap_suggest(r, 5, "Parity Monthly Food") and \
            _verify(tag + "-budget-tap", 5, "Parity Monthly Food"):
        print("BUDGET TAP-ONLY SELECTED True", flush=True)
        return True
    print("BUDGET TAP-ONLY SELECTED False (initial list absent)", flush=True)
    return False

def _switch_source_tap_only(tag):
    """Switch source by tapping the field and the other account, with
    no clearing/typing first (reporter route). Fall back to _auto
    only if the other account is not in the initial list, and say so."""
    hide_kb(); time.sleep(1)
    r = dump(tag + "-switch-tap-probe"); edits = _edits(r)
    print("SWITCH TAP-ONLY edits", [n.get("text") for n in edits], flush=True)
    if len(edits) > 2:
        tap_node(edits[2]); time.sleep(2); hide_kb(); time.sleep(1)
        r = dump(tag + "-switch-tap-dropdown")
        print("SWITCH TAP-ONLY DROPDOWN",
              [n.get("content-desc") for n in nodes(r)
               if (n.get("content-desc") or "").startswith("Parity")],
              flush=True)
        if _tap_suggest(r, 2, "Parity Cash Wallet") and \
                _verify(tag + "-switch-tap", 2, "Parity Cash Wallet"):
            print("SWITCH TAP-ONLY True", flush=True)
            return True
    print("SWITCH TAP-ONLY False, fallback _auto clear+type", flush=True)
    return _auto(tag + "-source-switch", 2, "Source",
                 "Parity Cash Wallet", "Parity C")

def do_task(tag, second=False):
    """Issue #795: budget works with default source; switching source
    to another asset empties/removes budget. Main route fills form incl.
    budget on default source, switches source last, saves.
    Honest actions: add1 + title2 + amount2 + source-default2 + dest2 +
    category2 + switch-source2 + budget2 + save1 = 16 (tap field + tap
    option per autocomplete; typing fallback is harness recovery, not
    counted as extra task steps)."""
    # CONTINUE-8C: reporter form loads with the default source
    # pre-configured/prefilled and budget working; switching source
    # breaks the budget initial list. Locked run 51618346031 entered
    # from Dashboard with source empty, manually selected default,
    # never opened budget pre-switch, cleared text to switch, and
    # budget initial list appeared (right 3/3). Stack the faithful
    # conditions: account-entry prefilled source if navigation allows
    # (fallback Dashboard), open budget pre-switch without selecting,
    # tap-only switch, tap-only budget (no typing workaround).
    entered = False
    if not second:
        try:
            entered = _account_entry(tag)
        except Exception as e:
            print("ACCOUNT ENTRY ERR", repr(e), flush=True)
        print("ENTRY account-prefilled", entered, flush=True)
    if not entered:
        tap_any(["fab", "add"], ["Add Transaction", "Add transaction",
                                 "New transaction", "Add", "+"],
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
    budget_done = False
    if second:
        # alt route: budget on default source, switch last, save
        _auto(tag + "-source-default", 2, "Source",
              "Parity Default Checking", "Parity D")
        _auto(tag + "-dest", 3, "Destination", "Parity Groceries Store", "Parity G")
        _auto(tag + "-cat", 4, "Category", "Parity Food", "Parity F")
        ok = _auto(tag + "-budget", 5, "Budget", "Parity Monthly Food",
                   "Parity M", timeout=30)
        print("BUDGET SELECTED pre-switch", ok, flush=True)
        budget_done = True
        _auto(tag + "-source-switch", 2, "Source", "Parity Cash Wallet", "Parity C")
    else:
        # main: default source, dest+cat (withdrawal established),
        # THEN switch source, then budget attempt (issue #795 order
        # variant; switch-before-dest saved budget right in buggy
        # explores 51561805876 + 51612842048).
        r = dump(tag + "-pre-switch")
        print("PRE-SWITCH edits", [n.get("text") for n in _edits(r)], flush=True)
        edits = _edits(r)
        if not (len(edits) > 2 and edits[2].get("text") == "Parity Default Checking"):
            _auto(tag + "-source-default", 2, "Source",
                  "Parity Default Checking", "Parity D")
        _auto(tag + "-dest", 3, "Destination", "Parity Groceries Store", "Parity G")
        _auto(tag + "-cat", 4, "Category", "Parity Food", "Parity F")
        r = dump(tag + "-pre-switch2")
        print("PRE-SWITCH2 edits", [n.get("text") for n in _edits(r)], flush=True)
        # Reporter step 2: budget dropdown shows all budgets on the
        # default source. Open it, observe, do not select.
        edits = _edits(r)
        if len(edits) >= 7:
            tap_node(edits[5]); time.sleep(2); hide_kb(); time.sleep(1)
            r = dump(tag + "-budget-pre-switch")
            print("BUDGET PRE-SWITCH DROPDOWN",
                  [n.get("content-desc") for n in nodes(r)
                   if (n.get("content-desc") or "").startswith("Parity")],
                  flush=True)
        _switch_source_tap_only(tag)
        hide_kb(); time.sleep(1)
        r = dump(tag + "-post-switch")
        print("POST-SWITCH edits", [n.get("text") for n in _edits(r)], flush=True)
    if not budget_done:
        ok = _budget_tap_only(tag)
        print("BUDGET SELECTED", ok, flush=True)
    hide_kb(); time.sleep(1)
    r = dump(tag + "-before-save")
    print("BEFORE-SAVE edits", [n.get("text") for n in _edits(r)], flush=True)
    # late suggestion dropdown still open with empty budget field: tap it
    sc = _suggest_nodes(r, "Parity Monthly Food")
    edits = _edits(r)
    if sc and len(edits) >= 7 and not (edits[5].get("text") or ""):
        print("late budget suggestion, tapping", flush=True)
        _tap_suggest(r, 5, "Parity Monthly Food"); hide_kb()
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
        if _anr_wait(r, tag):
            continue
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
