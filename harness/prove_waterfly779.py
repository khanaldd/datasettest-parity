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
    # Classify by instant vs now: right = saved at local now; wrong =
    # UTC wall time stored as Oslo local, i.e. 1h (winter) / 2h (summer)
    # in the past. Offset alone cannot distinguish in winter.
    import datetime
    raw = str(out[0].get("date") or "")
    try:
        dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None: dt = dt.replace(tzinfo=datetime.timezone.utc)
        delta_min = (dt - datetime.datetime.now(datetime.timezone.utc)).total_seconds() / 60
    except Exception:
        delta_min = None
    print("oslo raw date", raw, "delta_min_vs_now", delta_min, flush=True)
    if delta_min is not None and abs(delta_min) <= 25:
        return {"date": "Europe/Oslo local +02:00"}
    if delta_min is not None and -150 <= delta_min <= -40:
        return {"date": "UTC wall time (2h early summer)"}
    return {"date": raw}
def do_task(tag, second=False):
    adb("shell","setprop","persist.sys.timezone","Europe/Oslo")
    epoch = os.environ.get("FIXED_EPOCH", "")
    if epoch: adb("shell","date","-s",f"@{epoch}")
    dump(tag+"-home")
    tap_any(["add","fab"], ["Add Transaction", "Add transaction", "New transaction", "+"], tag+"-add"); time.sleep(3)
    r = dump(tag+"-form"); print("WATERFLY FORM", texts(r), flush=True)
    print("default date/time in dump is the bug surface: NEVER touch it", flush=True)
    # 51344857877: fields are Transaction Title / amount row / Source
    # Account / Destination Account / Category / Tags (no "Description");
    # generic set_field overwrote title with amount. Fill positionally:
    # EditTexts in order at top of form = [title, amount, ...].
    hide_kb(); time.sleep(1)
    r = dump(tag+"-form-top")
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("waterfly top edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
    if len(edits) < 2:
        raise RuntimeError(f"waterfly form edits<2 ui={texts(r)}")
    tap_node(edits[0]); time.sleep(0.8); clear_field(); type_value("Parity Oslo shop"); hide_kb()
    r = dump(tag+"-desc-done"); print("WATERFLY DESC", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    # amount is the EditText whose current text is not the description,
    # preferring the one below the title field
    amt = next((n for n in edits if (n.get("text") or "") != "Parity Oslo shop"), None)
    if amt is None: raise RuntimeError(f"waterfly amount field not found ui={texts(r)}")
    tap_node(amt); time.sleep(0.8); clear_field(); type_value("42.50"); hide_kb()
    r = dump(tag+"-amount-done"); print("WATERFLY AMOUNT", texts(r), flush=True)
    # 51350393709: labels absent from semantics; EditTexts positional
    # [title, amount, source, destination, category, tags, ...] and are
    # autocomplete fields: tap, type value, tap suggestion if shown.
    for idx, lab, val in [(2,"Source Account","Parity Checking"),
                          (3,"Destination Account","Parity Store"),
                          (4,"Category","Parity Food"),
                          (5,"Notes","oslo tz")]:
        try:
            r = dump(tag+"-"+lab.lower().replace(" ","-")+"-probe")
            edits = [n for n in nodes(r) if "EditText" in n.get("class","")]
            print("waterfly edits", lab, [(n.get("text"),n.get("bounds")) for n in edits], flush=True)
            if idx >= len(edits):
                adb("shell","input","swipe","540","1600","540","500","700"); time.sleep(1.2)
                r = dump(tag+"-"+lab.lower().replace(" ","-")+"-probe2")
                edits = [n for n in nodes(r) if "EditText" in n.get("class","")]
            tap_node(edits[idx]); time.sleep(1); clear_field()
            type_value(val.split()[0]); time.sleep(2.5)  # prefix triggers suggestions
            r = dump(tag+"-"+lab.lower().replace(" ","-")+"-suggest")
            print("WATERFLY SUGGEST", lab, texts(r), flush=True)
            def _desc_cands(rr):
                return [n for n in nodes(rr) if (n.get("content-desc") or "").strip() == val
                        or ((n.get("text") or "").strip() == val and "EditText" not in n.get("class", ""))]
            scands = _desc_cands(r)
            if not scands:
                adb("shell","input","keyevent","KEYCODE_DEL"); time.sleep(2.5)
                r = dump(tag+"-"+lab.lower().replace(" ","-")+"-suggest-del")
                print("WATERFLY SUGGEST DEL", lab, texts(r), flush=True)
                scands = _desc_cands(r)
            if not scands:
                x, y = center(edits[idx]); adb("shell","input","tap",str(x),str(y+170)); time.sleep(1.5)
                r = dump(tag+"-"+lab.lower().replace(" ","-")+"-suggest2")
                print("WATERFLY SUGGEST2", lab, texts(r), flush=True)
                scands = _desc_cands(r)
            if scands:
                tap_node(scands[-1]); time.sleep(1.5)
            else:
                tap_node(edits[idx]); time.sleep(0.8); clear_field(); type_value(val); time.sleep(1)
            time.sleep(1)
            r = dump(tag+"-"+lab.lower().replace(" ","-")+"-typed")
            print("WATERFLY TYPED", lab, texts(r), flush=True)
            cands = [n for n in exact_nodes(r, val) if "EditText" not in n.get("class","")]
            if cands: tap_node(cands[-1]); time.sleep(1.5)
            hide_kb(); time.sleep(0.8)
        except Exception as e: print("picker miss", lab, e, flush=True)
    # budget: scroll down, fill next autocomplete if a Parity Monthly
    # suggestion appears; optional for save, do not overwrite title.
    try:
        adb("shell","input","swipe","540","1700","540","500","700"); time.sleep(1.2)
        r = dump(tag+"-budget-probe"); print("WATERFLY BUDGET PROBE", texts(r), flush=True)
        edits = [n for n in nodes(r) if "EditText" in n.get("class","")]
        print("waterfly budget edits", [(n.get("text"),n.get("bounds")) for n in edits], flush=True)
    except Exception as e: print("budget probe miss", e, flush=True)
    # scroll back to top so Save (top bar) is reachable / visible in dump
    for _ in range(3):
        adb("shell", "input", "swipe", "540", "700", "540", "1800", "400"); time.sleep(0.8)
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
