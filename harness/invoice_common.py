"""Invoice Ninja helpers for TeamA 596/663. Made-up account seeded via
IN_USER_EMAIL/IN_PASSWORD in compose; token in memory, never printed."""
import json, urllib.request, urllib.error
from common import USER, PASS
from api import Client, wait_health

EMAIL = "parity@example.invalid"
_tok = [None]

def _quiet(c, method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(c.headers)
    if data: h["Content-Type"] = "application/json"
    req = urllib.request.Request(c.base + path, method=method, data=data,
                                 headers=h)
    try:
        with c.opener.open(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "ignore")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw

def auth(port):
    c = Client(f"http://127.0.0.1:{port}")
    wait_health(c, "/", want=(200, 302, 401, 403, 404))
    if _tok[0]:
        c.headers["X-Api-Token"] = _tok[0]
        c.headers["Authorization"] = "Bearer " + _tok[0]
        return c
    for email in (EMAIL, USER):
        code, out = _quiet(c, "POST", "/api/v1/login",
                           {"email": email, "password": PASS})
        tok = None
        try:
            tok = out["data"][0]["token"]["token"]
        except Exception:
            pass
        print("invoice login", email, code, "token" if tok else
              str(out)[:300], flush=True)
        if tok:
            _tok[0] = tok
            c.headers["X-Api-Token"] = tok
            c.headers["Authorization"] = "Bearer " + tok
            return c
    raise RuntimeError("invoice seed gate: login failed "
                       "(IN_USER_EMAIL seed / app exited?)")

def rows(c, path):
    code, out = c.json("GET", path)
    print("get", path, code, str(out)[:500], flush=True)
    if isinstance(out, dict):
        return out.get("data") or []
    return out if isinstance(out, list) else []

def ensure_named(c, path, name):
    for r in rows(c, path + "?per_page=100"):
        if isinstance(r, dict) and r.get("name") == name:
            return r
    code, out = c.json("POST", path, {"name": name})
    print("create", path, name, code, str(out)[:300], flush=True)
    for r in rows(c, path + "?per_page=100"):
        if isinstance(r, dict) and r.get("name") == name:
            return r
    raise RuntimeError(f"invoice seed gate: {path} {name} not created")

def statics_id(c, kind, code_want):
    code, out = _quiet(c, "GET", "/api/v1/statics")
    print("statics", code, list(out) if isinstance(out, dict) else out,
          flush=True)
    items = []
    if isinstance(out, dict):
        items = out.get(kind) or (out.get("data") or {}).get(kind) or []
    for it in items:
        if isinstance(it, dict) and (it.get("code") == code_want
                                     or it.get("name") == code_want):
            print("statics", kind, code_want, "id", it.get("id"),
                  flush=True)
            return str(it.get("id"))
    print("statics miss", kind, code_want,
          [(i.get("id"), i.get("code"), i.get("name"))
           for i in items if isinstance(i, dict)][:20], flush=True)
    return None

def delete_amount(c, path, amount):
    for r in rows(c, path + "?per_page=100"):
        if isinstance(r, dict) and str(r.get("amount")) in \
                (str(amount), f"{amount}.0", f"{amount}.00"):
            print("delete", path, r.get("id"),
                  c.req("DELETE", f"{path}/{r['id']}")[0], flush=True)

def seed_common(port, amount, recurring=False):
    c = auth(port)
    ensure_named(c, "/api/v1/vendors", "Parity Vendor")
    ensure_named(c, "/api/v1/expense_categories", "Parity Category")
    delete_amount(c, "/api/v1/expenses", amount)
    if recurring:
        delete_amount(c, "/api/v1/recurring_expenses", amount)
    return c


def setup_invoice(tag, app_url):
    """51308217021 Flutter login: Self-Hosted toggle, Email/Password/
    URL fields (single EditText exposed). Coordinate fill."""
    import time as _t
    from common import (dump, texts, exact_nodes, tap_any, try_tap,
                        hide_kb, adb, clear_field, type_value, PASS,
                        dismiss_dialogs, center)
    r = dump(tag + "-inv-setup0"); print("INV SETUP", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Self-Hosted"):
        tap_any([], ["Self-Hosted"], tag + "-inv-selfhosted"); _t.sleep(2)
    r = dump(tag + "-inv-form"); print("INV FORM", texts(r), flush=True)
    # screenshot-locked field centres (1080x2400): Email 1150,
    # Password 1310, URL ~1470 (appears in self-hosted mode)
    for val, y, name in [(EMAIL, 870, "email"), (PASS, 1025, "pass"),
                         (app_url, 1335, "url")]:
        adb("shell", "input", "tap", "540", str(y)); _t.sleep(1)
        clear_field()
        if "@" in val:  # 663 app drops @ via input text
            a, b = val.split("@", 1)
            type_value(a)
            adb("shell", "input", "keyevent", "77")  # KEYCODE_AT
            type_value(b)
        else:
            type_value(val)
        _t.sleep(0.5)
        dump(tag + f"-inv-{name}-typed")
    hide_kb()
    r = dump(tag + "-inv-filled"); print("INV FILLED", texts(r), flush=True)
    tap_any([], ["Login with email", "Login"], tag + "-inv-login")
    for i in range(10):
        _t.sleep(4)
        r = dump(f"{tag}-inv-after{i}"); r = dismiss_dialogs(r, tag)
        print("INV AFTER", i, texts(r), flush=True)
        flat = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        if "Welcome to Invoice Ninja" in flat:
            hide_kb(); _t.sleep(1)
            if not try_tap([], ["CLOSE", "Close"], tag + "-inv-welcome-close"):
                adb("shell", "input", "tap", "540", "1370")
            _t.sleep(3); continue
        if "Select Platform" not in flat:
            return r
    raise RuntimeError(f"invoice app login gate ui={texts(r)}")
