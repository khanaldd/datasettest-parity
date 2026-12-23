#!/usr/bin/env python3
"""grocy-731 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 15 actions.
Bug: new product created from shopping-list entry reverts list to default;
saved shopping_list_id=default. Fixed 3.3.0 + web save Weekend id.
Seed via Grocy API: session login (default admin/admin, change-attempt) or
GROCY_API_KEY env; ensure location Pantry, unit Piece, lists Default/Weekend,
delete Parity Oats product + its list items each arm. IDs recorded in get()."""
import os, sys, time, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12303, "xyz.zedler.patrick.grocy"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
_c, _ids = None, {}

def client():
    global _c
    if _c:
        return _c
    c = Client(BASE); wait_health(c, "/")
    key = os.environ.get("GROCY_API_KEY")
    if key:
        c.headers["GROCY-API-KEY"] = key
    else:
        # default admin/admin session; then try creating an API key for app login
        code, html = c.req("GET", "/login")
        m = re.search(r'name="_token"[^>]*value="([^"]+)"', html)
        c.req("POST", "/login", {"username": "admin", "password": "admin",
              **({"_token": m.group(1)} if m else {})}, form=True)
        code, d = c.json("GET", "/api/objects/shopping_lists")
        print("session api probe", code, str(d)[:500], flush=True)
        if code != 200:
            raise RuntimeError("grocy API auth failed (explore: default creds/API key)")
    _c = c
    return c

def objects(c, entity):
    code, d = c.json("GET", f"/api/objects/{entity}")
    return d if isinstance(d, list) else []

def ensure(c, entity, name, extra=None):
    for r in objects(c, entity):
        if r.get("name") == name:
            return r["id"]
    code, d = c.json("POST", f"/api/objects/{entity}", {"name": name, **(extra or {})})
    print("ensure", entity, name, code, str(d)[:300], flush=True)
    if isinstance(d, dict) and d.get("created_object_id"):
        return d["created_object_id"]
    for r in objects(c, entity):
        if r.get("name") == name:
            return r["id"]
    raise RuntimeError(f"ensure {entity}/{name} failed code={code}")

def seed():
    c = client()
    loc = ensure(c, "locations", "Pantry")
    unit = ensure(c, "quantity_units", "Piece")
    lists = objects(c, "shopping_lists")
    print("lists raw", lists, flush=True)
    default_id = lists[0]["id"] if lists else ensure(c, "shopping_lists", "Default")
    # rename first list to Default if it has another name (id mapping is what counts)
    weekend_id = ensure(c, "shopping_lists", "Weekend")
    if str(weekend_id) == str(default_id):
        raise RuntimeError("seed gate: Weekend == default list id")
    _ids.update(default=str(default_id), weekend=str(weekend_id), loc=loc, unit=unit)
    for p in objects(c, "products"):
        if p.get("name") == "Parity Oats 731":
            for it in objects(c, "shopping_list"):
                if str(it.get("product_id")) == str(p["id"]):
                    c.json("DELETE", f"/api/objects/shopping_list/{it['id']}")
            c.json("DELETE", f"/api/objects/products/{p['id']}")
    print("seed ids", _ids, flush=True)
    return get()

def get():
    c = client()
    prod = next((p for p in objects(c, "products")
                 if p.get("name") == "Parity Oats 731"), None)
    if not prod:
        return {"product": "Parity Oats 731", "amount": None, "shopping_list": None}
    items = [i for i in objects(c, "shopping_list")
             if str(i.get("product_id")) == str(prod["id"])]
    print("list items raw", items, "ids", _ids, flush=True)
    if not items:
        return {"product": "Parity Oats 731", "amount": None, "shopping_list": None}
    it = items[0]
    lst = {"Weekend" if str(it.get("shopping_list_id")) == _ids.get("weekend")
           else "Default" if str(it.get("shopping_list_id")) == _ids.get("default")
           else str(it.get("shopping_list_id"))}
    return {"product": "Parity Oats 731",
            "amount": int(float(it.get("amount") or 0)),
            "shopping_list": next(iter(lst))}

def ensure_api_key():
    """Create/read a Grocy API key via the session-authenticated web UI.

    51435866044: GET /manageapikeys/new?description=parity returned 200
    (59k page) but regex scrape missed the key format, POST variants
    500/404, and the in-app 'Create key' route stranded the harness on
    the Grocy web login in Chrome. Fix: harvest token-like candidate
    strings from the manageapikeys pages and TEST each as
    GROCY-API-KEY against the API; the key value is never printed."""
    c = client()
    env_key = os.environ.get("GROCY_API_KEY", "")
    if env_key:
        return env_key
    def try_key(k):
        import urllib.request, urllib.error
        req = urllib.request.Request(
            BASE + "/api/objects/shopping_lists",
            headers={"GROCY-API-KEY": k})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.status == 200
        except Exception:
            return False
    seen = set()
    for path in ("/manageapikeys/new?description=parity",
                 "/manageapikeys", "/manageapikeys/new?description=parity2"):
        code, html = c.req("GET", path)
        print("api-keys page", path, code, len(html or ""), flush=True)
        if code != 200:
            continue
        cands = re.findall(r"[A-Za-z0-9+/=_\-]{20,}", html or "")
        # longest first; skip obvious asset/version strings
        cands = sorted(set(cands), key=len, reverse=True)
        print("api-key candidates", len(cands),
              "lengths", sorted({len(x) for x in cands}, reverse=True)[:10],
              flush=True)
        for k in cands[:250]:
            if k in seen or k.lower().endswith((".js", ".css")):
                continue
            seen.add(k)
            if try_key(k):
                print("api key verified via candidate test, len", len(k),
                      flush=True)
                return k
    print("api key: no candidate verified", flush=True)
    return ""

def setup_grocy(tag):
    """Round4 51280960233 flow, locked from the log:
    Get started -> Own server -> camera permission (deny) -> QR Login
    screen -> 'Enter data manually' -> manual form. The generic
    setup_server_login tapped the 'Login' TITLE and then hunted for
    Shopping list on the login screen. Here: dismiss permission,
    tap enter_manually, fill whatever fields the manual form shows
    (server URL first; API key if asked, else admin/admin), submit
    with an exact clickable button, and gate on leaving Login."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    if exact_nodes(r, "Get started"):
        tap_any([], ["Get started"], tag + "-entry"); time.sleep(2)
        r = dump(tag + "-type"); print("TYPE UI", texts(r), flush=True)
    if exact_nodes(r, "Own server"):
        tap_any([], ["Own server"], tag + "-own-server"); time.sleep(2)
    r = dump(tag + "-login-screen"); print("LOGIN UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)  # camera permission prompt
    r = dump(tag + "-login-screen2"); print("LOGIN UI2", texts(r), flush=True)
    if find(r, rid="enter_manually") or exact_nodes(r, "Enter data manually"):
        tap_any(["enter_manually"], ["Enter data manually"], tag + "-manual")
        time.sleep(2)
    r = dump(tag + "-manual-form"); print("MANUAL UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    # Server URL: labelled field, else first EditText.
    try:
        set_field(["server", "url", "host", "address"],
                  ["Server URL", "Server address", "Server", "URL", "Host"],
                  APP_URL, tag + "-server")
    except Exception as e:
        print("server field miss, trying first EditText", e, flush=True)
        edits = [n for n in nodes(dump(tag + "-server-fallback"))
                 if "EditText" in n.get("class", "")]
        if not edits:
            raise RuntimeError(f"grocy manual form has no EditText ui={texts(r)}")
        set_field_by_label("Server", APP_URL, tag + "-server-first")
    r = dump(tag + "-after-server"); print("AFTER SERVER UI", texts(r), flush=True)
    labels = " ".join((n.get("text") or "") for n in nodes(r)).lower()
    if "api key" in labels or "api-key" in labels:
        # 51301707746: api_keys entity not exposed via REST; the form
        # itself has HTTP radio + 'Create key' button. Use those.
        if exact_nodes(r, "HTTP"):
            tap_any([], ["HTTP"], tag + "-http-radio"); time.sleep(1)
            r = dump(tag + "-http-on"); print("HTTP ON", texts(r), flush=True)
            # re-fill server as host:port if scheme got stripped/kept
            cur = [n.get("text") for n in nodes(r)
                   if "server_url" in (n.get("resource-id") or "")]
            print("server field now", cur, flush=True)
            if not cur or "10.0.2.2" not in str(cur):
                set_field(["server_url"], ["Server URL"], APP_URL,
                          tag + "-server2")
        key = ensure_api_key()
        if key:
            set_field(["api_key", "apikey", "key"],
                      ["API key", "API-Key", "Key"], key, tag + "-apikey")
        elif exact_nodes(dump(tag + "-pre-create"), "Create key"):
            tap_any([], ["Create key"], tag + "-create-key"); time.sleep(3)
            r = dump(tag + "-create-key-open")
            print("CREATE KEY UI", texts(r), flush=True)
            r = dismiss_dialogs(r, tag)
            # web login form inside app/Chrome: admin/admin made-up
            for lab, val in [("Username", "admin"), ("User name", "admin"),
                             ("Password", "admin")]:
                if exact_nodes(r, lab):
                    try:
                        set_field([lab.lower()], [lab], val,
                                  tag + "-ck-" + lab.lower())
                    except Exception as e:
                        print("ck field miss", lab, e, flush=True)
            r = dump(tag + "-ck-filled"); print("CK FILLED", texts(r), flush=True)
            for btn in ["Login", "Log in", "Sign in", "Create", "Save",
                        "Add", "Generate", "OK"]:
                if exact_nodes(r, btn):
                    tap_any([], [btn], tag + "-ck-submit"); break
            time.sleep(4); r = dump(tag + "-ck-after")
            print("CK AFTER", texts(r), flush=True)
            # key may auto-fill api_key field; never print its value
            filled = [n for n in nodes(r)
                      if "api_key" in (n.get("resource-id") or "")
                      and (n.get("text") or "") not in ("", "Valid API key")]
            print("api_key field filled:", bool(filled), flush=True)
            if not filled and exact_nodes(r, "Valid API key"):
                raise RuntimeError("grocy Create key did not fill API key; "
                                   f"ui={texts(r)}")
        else:
            raise RuntimeError("grocy manual form needs API key, no REST "
                               "key and no Create key button")
    if "username" in labels or "user name" in labels:
        set_field(["username", "user"], ["Username", "User name", "User"],
                  "admin", tag + "-user")
    if "password" in labels:
        set_field(["password"], ["Password"], "admin", tag + "-pass")
    hide_kb()
    r = dump(tag + "-setup-filled"); print("SETUP FILLED", texts(r), flush=True)
    # Submit: exact clickable Login/Connect/Save/Done only (tap_any
    # exact-click phase); the 'Login' title is not clickable.
    tap_any(["login", "connect", "save", "done", "next"],
            ["Login", "Log in", "Connect", "Save", "Done", "Next"],
            tag + "-submit")
    for i in range(8):
        time.sleep(3)
        r = dump(tag + f"-after-setup{i}")
        print("AFTER SETUP", texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
        t = " ".join((x[0] or "") for x in texts(r))
        if "Enter data manually" in t:
            raise RuntimeError(f"grocy still on QR login screen after submit ui={texts(r)}")
        if "Shopping" in t or "Grocy" in t and "Login" not in t:
            return
    print("grocy after-setup state unclear, proceeding to lists gate",
          texts(r), flush=True)


def dump_fresh(name):
    """51440776701: uiautomator dump returned the STALE list-page
    hierarchy for 15s while the New entry form (keyboard open) was
    on screen (png proof). Delete w.xml first, hide keyboard, and
    retry so a failed dump cannot masquerade as the old window."""
    import xml.etree.ElementTree as ET
    hide_kb(); time.sleep(1)
    for i in range(6):
        adb("shell", "rm", "-f", "/sdcard/w.xml")
        out = adb("shell", "uiautomator", "dump", "/sdcard/w.xml")
        xml = adb("shell", "cat", "/sdcard/w.xml").stdout
        print("dump_fresh", name, i, (out.stdout or out.stderr)[:120],
              len(xml), flush=True)
        if len(xml) > 500:
            evid = os.environ.get("EVIDENCE_DIR", "evidence")
            open(f"{evid}/{name}.xml", "w").write(xml)
            try:
                return ET.fromstring(xml)
            except Exception:
                pass
        time.sleep(2)
    return dump(name)

def pick(tag, labels, value):
    # Tap the LOWEST exact-label node: entry form shows label+value
    # ('Shopping list' / 'Shopping list'); toolbar title must not win.
    r = dump_fresh(tag + "-open-probe"); print("PICK OPEN", labels, texts(r), flush=True)
    cands = []
    for lab in labels:
        cands += exact_nodes(r, lab)
    cands = [n for n in cands if center(n)[1] > 300]
    if cands:
        cands.sort(key=lambda n: center(n)[1])
        print("pick open tap", cands[-1].get("text"), cands[-1].get("bounds"), flush=True)
        tap_node(cands[-1])
    else:
        tap_any([], labels, tag + "-open")
    time.sleep(2)
    r = dump(tag + "-picker"); print("PICKER", labels, texts(r), flush=True)
    tap_any([], [value], tag + "-value"); time.sleep(1.5); dump(tag + "-picked")

def tap_xy(x, y, name):
    print("tap_xy", name, x, y, flush=True)
    adb("shell", "input", "tap", str(x), str(y)); time.sleep(2)
    dump(name)

def cloud_save(tag):
    """Cloud FAB bottom-right; keyboard must be hidden first so the
    FAB sits at its no-keyboard position (965,2230 on 1080x2400)."""
    hide_kb(); time.sleep(1); dump(tag + "-pre-cloud")
    tap_xy(965, 2230, tag + "-cloud")

def do_task(tag, second=False):
    # 51442637492: New entry form never reaches uiautomator idle
    # ('could not get idle state', cursor/animation), so dump-based
    # taps on that form are impossible. Layout is fixed on the
    # 1080x2400 emulator (screenshots 51439240907/51442637492):
    # list value (270,435), Product (540,600), Amount (450,815),
    # cloud FAB (965,2230 kb-hidden). Picker/dialog screens dump ok.
    if not try_tap([], ["Shopping list", "Shopping lists"], tag + "-lists"):
        r = dump(tag + "-home"); print("HOME UI", texts(r), flush=True)
        if exact_nodes(r, "Enter data manually"):
            raise RuntimeError(f"grocy not logged in (QR login screen) ui={texts(r)}")
        scroll_to("Shopping", tag + "-lists-scroll")
        tap_any([], ["Shopping list", "Shopping lists", "Shopping"],
                tag + "-lists2")
    time.sleep(2); dump(tag + "-list")
    tap_any(["fab_main", "fab", "add"], ["New entry", "Add", "New", "+"], tag + "-new-entry")
    time.sleep(3); dump(tag + "-entry-form")  # png evidence; xml may be stale
    def pick_list():
        tap_xy(270, 435, tag + "-list-open")
        r = dump_fresh(tag + "-list-picker")
        print("LIST PICKER", texts(r), flush=True)
        tap_any([], ["Weekend"], tag + "-list-value")
        time.sleep(2); dump(tag + "-list-picked")
    def type_product():
        tap_xy(540, 600, tag + "-product-tap")
        clear_field(); type_value("Parity Oats 731")
        time.sleep(1); dump(tag + "-product-typed"); hide_kb(); time.sleep(1)
    if second:  # alt route: product name first, then list selector
        type_product(); pick_list()
    else:
        pick_list(); type_product()
    cloud_save(tag + "-continue")
    time.sleep(2); r = dump_fresh(tag + "-create-product")
    print("CREATE", texts(r), flush=True)
    # Unknown-input dialog: radio 'Create new product and use input
    # as name' + Proceed (51447248898).
    tap_any([], ["Create new product and use input as name",
                 "Create new product", "Create product"],
            tag + "-create-new")  # BUG STEP: list selection lost here (buggy)
    time.sleep(1)
    try_tap([], ["Proceed"], tag + "-create-proceed")
    time.sleep(2); dump(tag + "-product-form")
    # Create-product sections open subpages with 'None selected'
    # fields (51449381750): section -> first None selected -> value -> back.
    def subpick(name, section, value):
        tap_any([], [section], tag + f"-{name}-section"); time.sleep(2)
        r = dump_fresh(tag + f"-{name}-page"); print(name.upper(), texts(r), flush=True)
        nones = [n for n in exact_nodes(r, "None selected")]
        if not nones:
            raise RuntimeError(f"grocy {name}: no None selected ui={texts(r)}")
        nones.sort(key=lambda n: center(n)[1]); tap_node(nones[0]); time.sleep(2)
        r = dump_fresh(tag + f"-{name}-picker"); print(name.upper(), "PICKER", texts(r), flush=True)
        tap_any([], [value], tag + f"-{name}-value"); time.sleep(2)
        dump(tag + f"-{name}-picked")
        back(); time.sleep(2); dump(tag + f"-{name}-back")
    try: subpick("location", "Default location", "Pantry")
    except Exception as e: print("location miss", e, flush=True); back(); time.sleep(2)
    try: subpick("unit", "Quantity unit", "Piece")
    except Exception as e: print("unit miss", e, flush=True); back(); time.sleep(2)
    dump(tag + "-before-save-product")
    cloud_save(tag + "-save-product")
    time.sleep(3); dump(tag + "-after-save-product")
    # Back on entry form (or list): set amount 2 by coordinates.
    tap_xy(450, 815, tag + "-amount-tap")
    clear_field(); type_value("2"); time.sleep(1)
    dump(tag + "-before-save")
    cloud_save(tag + "-save")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    for perm in ("CAMERA", "POST_NOTIFICATIONS"):
        adb("shell", "pm", "grant", pkg, f"android.permission.{perm}")
    launch(pkg, tag)
    setup_grocy(tag)
    do_task(tag, second=second); time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
