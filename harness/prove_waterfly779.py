#!/usr/bin/env python3
"""waterfly-779: default transaction time is UTC not Europe/Oslo; save untouched, right +02:00 local. HARD APK-pair gate (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12913, "com.dreautall.waterflyiii"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

EMAIL = "parity@example.invalid"
_c, _token = None, None
def csrf(html):
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', html) or re.search(r'csrf-token" content="([^"]+)"', html)
    return m.group(1) if m else ""
def _ensure_passport_client():
    # 51294343398: POST /oauth/personal-access-tokens 500 "Personal
    # access client not found". Create it in the compose container;
    # stdout suppressed (artisan may print the client secret).
    import subprocess
    compose = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "cases", "waterfly-779", "docker",
                           "compose.yml")
    for args in (["php", "artisan", "passport:keys", "--no-interaction"],
                 ["php", "artisan", "passport:client", "--personal",
                  "--no-interaction"]):
        try:
            r = subprocess.run(["docker", "compose", "-f", compose,
                                "exec", "-T", "app"] + args,
                               capture_output=True, text=True, timeout=180)
            print("passport setup", args[2], "rc", r.returncode, flush=True)
        except Exception as e:
            print("passport setup", args[2], "ERR", repr(e), flush=True)
def client():
    global _c, _token
    if _c: return _c
    c = Client(BASE); wait_health(c, "/")
    code, html = c.req("GET", "/register")
    if code == 200 and "_token" in html:
        c.req("POST", "/register", {"_token": csrf(html), "name": USER, "email": EMAIL, "password": PASS, "password_confirmation": PASS}, form=True)
    code, html = c.req("GET", "/login")
    c.req("POST", "/login", {"_token": csrf(html), "email": EMAIL, "password": PASS}, form=True)
    code, html = c.req("GET", "/profile"); tok = csrf(html)
    def _try_pat(tok):
        global _token
        for path, body in [("/oauth/personal-access-tokens", {"name": "parity", "scopes": []}), ("/api/v1/oauth/personal-access-tokens", {"name": "parity"})]:
            code, d = c.json("POST", path, body, {"X-CSRF-TOKEN": tok, "Accept": "application/json"})
            if isinstance(d, dict):
                nested = d.get("token") if isinstance(d.get("token"), dict) else {}
                _token = d.get("accessToken") or d.get("access_token") or nested.get("access_token") or _token
            print("pat try", path, code, "ok" if _token else str(d)[:200], flush=True)
            if _token:
                break
    _try_pat(tok)
    if not _token:
        _ensure_passport_client()
        code, html = c.req("GET", "/profile"); tok = csrf(html)
        _try_pat(tok)
    if not _token:
        raise RuntimeError("PAT gate after passport:client --personal (51294343398); no UI-only proof")
    _c = Client(BASE); _c.headers["Authorization"] = "Bearer " + _token; _c.headers["Accept"] = "application/json"
    return _c
def ensure(c, path, payload):
    code, d = c.json("GET", path)
    key = "name" if "name" in payload else "tag"
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        if (r.get("attributes") or {}).get(key) == payload[key]: return r["id"]
    code, d = c.json("POST", path, payload)
    print("ensure", path, payload[key], code, flush=True)
    return (d.get("data") or {}).get("id") if isinstance(d, dict) else None
def seed():
    c = client(); import datetime
    first = datetime.date.today().replace(day=1).isoformat()
    ensure(c, "/api/v1/accounts", {"name":"Parity Checking","type":"asset","account_role":"defaultAsset","currency_code":"EUR","opening_balance":"1000","opening_balance_date":first})
    ensure(c, "/api/v1/accounts", {"name":"Parity Store","type":"expense"})
    ensure(c, "/api/v1/categories", {"name":"Parity Food"})
    bid = ensure(c, "/api/v1/budgets", {"name":"Parity Monthly"})
    ensure(c, "/api/v1/tags", {"tag":"parity-779"})
    code, d = c.json("GET", "/api/v1/search/transactions?query=description_contains:Parity%20Oslo%20shop")
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        print("delete prior txn", r.get("id"), c.req("DELETE", f"/api/v1/transactions/{r.get('id')}")[0], flush=True)
    print("CLOCK GATE: emulator+server TZ Europe/Oslo, fixed summer clock identical all arms (FIXED_EPOCH env)", flush=True)
    return get()
def get():
    c = client()
    code, d = c.json("GET", "/api/v1/search/transactions?query=description_contains:Parity%20Oslo%20shop")
    out = []
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        for s in ((r.get("attributes") or {}).get("transactions") or []):
            out.append({"date": s.get("date"), "amount": s.get("amount"), "description": s.get("description")})
    print("oslo txns", out, flush=True)
    if not out: return {"date": None}
    d = str(out[0].get("date") or "")
    return {"date": "Europe/Oslo local +02:00" if d.endswith("+02:00") else "UTC wall time (2h early summer)"}
def do_task(tag, second=False):
    adb("shell","setprop","persist.sys.timezone","Europe/Oslo")
    epoch = os.environ.get("FIXED_EPOCH", "")
    if epoch: adb("shell","date","-s",f"@{epoch}")
    dump(tag+"-home")
    tap_any(["add","fab"], ["Add Transaction", "Add transaction", "New transaction", "+"], tag+"-add"); time.sleep(3); dump(tag+"-form")
    print("default date/time in dump is the bug surface: NEVER touch it", flush=True)
    for j in range(4):
        r = dump(tag + f"-formscroll{j}"); print("WATERFLY FORM SCROLL", texts(r), flush=True)
        if exact_nodes(r, "Description"): break
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "400"); time.sleep(1.5)
    set_field(["description"], ["Description"], "Parity Oslo shop", tag+"-desc")
    set_field(["amount"], ["Amount"], "42.50", tag+"-amount"); hide_kb()
    for lab, val in [("Source","Parity Checking"),("Destination","Parity Store"),("Category","Parity Food"),("Budget","Parity Monthly")]:
        try:
            tap_any([], [lab], tag+"-"+lab.lower()); time.sleep(2); dump(tag+"-"+lab.lower()+"-picker")
            tap_any([], [val], tag+"-pick-"+val.lower().replace(" ","-")); time.sleep(2)
        except Exception as e: print("picker miss", lab, e, flush=True)
    try:
        tap_any([], ["Tags", "Tag"], tag+"-tags"); time.sleep(2); dump(tag+"-tags-picker")
        tap_any([], ["parity-779"], tag+"-pick-tag"); time.sleep(1.5)
    except Exception as e: print("tag miss", e, flush=True)
    try: set_field(["notes","note"], ["Notes", "Note"], "oslo tz", tag+"-note"); hide_kb()
    except Exception as e: print("note miss", e, flush=True)
    dump(tag+"-before-save")
    tap_any(["save","submit"], ["Save", "Submit", "Create"], tag+"-save"); time.sleep(6); dump(tag+"-after-save")


def waterfly_setup(tag):
    """51301031232: welcome form = HTTP/HTTPS toggle + URL EditText
    (https:// prefilled) + PAT field below; generic setup spliced
    user/pass into URL. Tap HTTP, fill host:port, scroll, fill PAT
    (in-memory token, never printed), tap Login desc."""
    if not _token:
        raise RuntimeError("waterfly setup gate: PAT not obtained in seed")
    r = dump(tag + "-setup0"); print("WATERFLY SETUP UI", texts(r), flush=True)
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
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    waterfly_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
