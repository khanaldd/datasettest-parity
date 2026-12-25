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
    if bid:
        import datetime as _dt
        last = (_dt.date.today().replace(day=28) + _dt.timedelta(days=4)).replace(day=1) - _dt.timedelta(days=1)
        print("budget limit", c.json("POST", f"/api/v1/budgets/{bid}/limits",
              {"start": first, "end": last.isoformat(), "amount": "400", "currency_code": "EUR"})[0], flush=True)
    ensure(c, "/api/v1/tags", {"tag":"parity-779"})
    code, d = c.json("GET", "/api/v1/transactions?limit=100")
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        splits = (r.get("attributes") or {}).get("transactions") or []
        if any(s.get("description") == "Parity Oslo shop" for s in splits):
            print("delete prior txn", r.get("id"), c.req("DELETE", f"/api/v1/transactions/{r.get('id')}")[0], flush=True)
    print("CLOCK GATE: emulator+server TZ Europe/Oslo, fixed summer clock identical all arms (FIXED_EPOCH env)", flush=True)
    return get()
def get():
    c = client()
    code, d = c.json("GET", "/api/v1/transactions?limit=100")
    out = []
    for r in (d.get("data") or []) if isinstance(d, dict) else []:
        for s in ((r.get("attributes") or {}).get("transactions") or []):
            if s.get("description") == "Parity Oslo shop":
                out.append({"date": s.get("date"), "amount": s.get("amount"),
                            "description": s.get("description"),
                            "source_name": s.get("source_name"),
                            "destination_name": s.get("destination_name"),
                            "category_name": s.get("category_name"),
                            "budget_name": s.get("budget_name"),
                            "tags": s.get("tags"), "notes": s.get("notes")})
    print("oslo txns", out, flush=True)
    if not out: return {"date": None}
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
        if idx >= len(edits) or (lab == "Budget" and len(edits) < 6):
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



def do_task(tag, second=False):
    """51715111905: old positional fill put 'oslo tz' into Budget (idx5
    once asset source selected) and left source 'Parit'; Save no-op all
    arms. Ported 795 _auto/_plain deterministic selection. Default
    date/time NEVER touched (bug surface). Main route: title, amount,
    source, destination, category, budget, tags/notes if exposed, save.
    Second route: destination/category before source."""
    adb("shell","setprop","persist.sys.timezone","Europe/Oslo")
    epoch = os.environ.get("FIXED_EPOCH", "")
    if epoch: adb("shell","date","-s",f"@{epoch}")
    dump(tag+"-home")
    tap_any(["fab","add"], ["Add Transaction","Add transaction","New transaction","Add","+"], tag+"-add")
    for i in range(12):
        time.sleep(2); r = _light(tag+f"-formwait{i}")
        if _anr_wait(r, tag): continue
        if len(_edits(r)) >= 6: break
    hide_kb(); r = dump(tag+"-form")
    print("FORM edits", [n.get("text") for n in _edits(r)], flush=True)
    print("default date/time in dump is the bug surface: NEVER touch it", flush=True)
    _plain(tag+"-desc", 0, "Parity Oslo shop")
    _plain(tag+"-amount", 1, "42.50")
    if second:
        _auto(tag+"-dest", 3, "Destination", "Parity Store", "Parity S")
        _auto(tag+"-cat", 4, "Category", "Parity Food", "Parity F")
        src_ok = _auto(tag+"-source", 2, "Source", "Parity Checking", "Parity C")
    else:
        src_ok = _auto(tag+"-source", 2, "Source", "Parity Checking", "Parity C")
        _auto(tag+"-dest", 3, "Destination", "Parity Store", "Parity S")
        _auto(tag+"-cat", 4, "Category", "Parity Food", "Parity F")
    print("SOURCE SELECTED", src_ok, flush=True)
    if src_ok:
        ok = _auto(tag+"-budget", 5, "Budget", "Parity Monthly", "Parity M", timeout=30)
        print("BUDGET SELECTED", ok, flush=True)
    hide_kb(); time.sleep(1)
    r = dump(tag+"-pre-notes"); edits = _edits(r)
    print("PRE-NOTES edits", [(n.get("text"), n.get("bounds")) for n in edits], flush=True)
    if len(edits) >= 8:
        _auto(tag+"-tags", 6, "Tags", "parity-779", "parity-7", timeout=20, type_only=True)
        _plain(tag+"-notes", 7, "oslo tz")
    elif len(edits) == 7:
        _plain(tag+"-notes", 6, "oslo tz")
    hide_kb(); time.sleep(1)
    r = dump(tag+"-before-save")
    print("BEFORE-SAVE edits", [n.get("text") for n in _edits(r)], flush=True)
    for i in range(3):
        r = _light(tag+f"-save-node{i}")
        if _anr_wait(r, tag): continue
        sv = [n for n in nodes(r) if (n.get("content-desc") or "") == "Save"]
        if sv: tap_node(sv[0])
        else: adb("shell","input","tap","934","200")
        for j in range(6):
            time.sleep(3); r = _light(tag+f"-save-poll{i}-{j}")
            if _anr_wait(r, tag): continue
            if not exact_nodes(r, "Add Transaction"): break
        print("SAVE TRY", i, "still-form", bool(exact_nodes(r, "Add Transaction")), flush=True)
        if not exact_nodes(r, "Add Transaction"): break
    time.sleep(3); dump(tag+"-after-save")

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

def set_oslo_tz(tag):
    """51723791181: device/browser TZ was UTC, so buggy AND fixed AND
    website all saved UTC wall as Oslo (+01) delta~-66. Faithful bug
    needs device TZ Europe/Oslo before app process start. setprop
    alone did not take (status bar UTC); use AlarmManager service
    call (setTimeZone) + settings, print device date as evidence."""
    print("device date before TZ", adb("shell","date").stdout.strip(), flush=True)
    adb("shell","settings","put","global","auto_time_zone","0")
    adb("shell","setprop","persist.sys.timezone","Europe/Oslo")
    r = adb("shell","service","call","alarm","3","s16","Europe/Oslo")
    print("service call alarm setTimeZone", r.stdout.strip()[:200], r.stderr.strip()[:200], flush=True)
    time.sleep(2)
    print("device date after TZ", adb("shell","date").stdout.strip(),
          "prop", adb("shell","getprop","persist.sys.timezone").stdout.strip(), flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    set_oslo_tz(tag)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    waterfly_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
