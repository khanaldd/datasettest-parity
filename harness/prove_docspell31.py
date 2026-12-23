#!/usr/bin/env python3
"""docspell-31 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Wrong: item name document-id-derived. Right: seeded filename.
51291863483: generic setup_server_login hunted server/user/pass fields
on Docspell Share, whose main screen is a target list (UI = title only,
empty list + unlabeled FAB/menu) -- there is no login form, and no
server account/source had been seeded (/sec/* 403). Fix: seed via API
(open signup collective/user -> login token -> create upload Source),
configure the app target URL to the source upload URL via the FAB/menu
(all clickable nodes dumped), push seeded PDF to Download, share it to
Docspell Share, read back item name with the auth token."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT = 12701
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'org.docspell.docspellshare'
PDF_NAME = "Parity Docspell 31.pdf"
_state = {"token": None, "source_id": None}

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c

def _quiet_json(c, method, path, body=None):
    """JSON call without printing body (login returns a token)."""
    import json as _j, urllib.request, urllib.error
    data = _j.dumps(body).encode() if body is not None else None
    h = dict(c.headers)
    if data: h["Content-Type"] = "application/json"
    req = urllib.request.Request(c.base + path, method=method, data=data,
                                 headers=h)
    try:
        with c.opener.open(req, timeout=30) as resp:
            return resp.status, _j.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try: return e.code, _j.loads(raw)
        except Exception: return e.code, raw

def _login(c):
    for account in ("parity/parity", "parity"):
        code, d = _quiet_json(c, "POST", "/api/v1/open/auth/login",
                              {"account": account, "password": PASS})
        print("docspell login", account, code,
              d.get("success") if isinstance(d, dict) else d, flush=True)
        if code == 200 and isinstance(d, dict) and d.get("token"):
            _state["token"] = d["token"]  # never printed
            return True
    return False

def auth_client():
    c = client()
    if not _state["token"] and not _login(c):
        raise RuntimeError("docspell seed gate: login failed (signup?)")
    c.headers["X-Docspell-Auth"] = _state["token"]
    return c

def _items(c):
    # 51299135239: q=Parity is invalid query syntax (400). Empty q =
    # all items in this fresh collective.
    for q in ("", "name:*"):
        code, d = c.json("GET", f"/api/v1/sec/item/search?q={q}")
        print("item search", repr(q), code, str(d)[:600], flush=True)
        if code == 200 and isinstance(d, dict):
            out = []
            for g in d.get("groups") or []:
                out += g.get("items", []) if isinstance(g, dict) else []
            return out
    return []

def seed():
    c = client()
    if not _login(c):
        code, d = _quiet_json(c, "POST", "/api/v1/open/signup/register",
                              {"collectiveName": "parity", "login": "parity",
                               "password": PASS})
        print("docspell signup", code,
              d.get("success") if isinstance(d, dict) else str(d)[:200],
              flush=True)
        if not _login(c):
            raise RuntimeError("docspell seed gate: signup+login failed")
    c = auth_client()
    for it in _items(c):
        if it.get("id"):
            print("delete item", c.req("DELETE",
                  f"/api/v1/sec/item/{it['id']}")[0], flush=True)
    # Source create: 51299135239 flat {name,enabled,priority} -> 422.
    # OpenAPI shape is nested {source:{abbrev,...}, tags:[]}; try
    # ladder (v0.34 era variants), then re-list and parse nested id.
    def parse_sources(d):
        rows = d if isinstance(d, list) else \
            (d.get("items") or []) if isinstance(d, dict) else []
        out = []
        for r in rows:
            if isinstance(r, dict):
                src = r.get("source") if isinstance(r.get("source"), dict) else r
                out.append(src)
        return out
    code, d = c.json("GET", "/api/v1/sec/source")
    print("sources", code, str(d)[:600], flush=True)
    src = next((s for s in parse_sources(d)
                if s.get("abbrev") == "parity" or s.get("name") == "parity"),
               None)
    if not src:
        full = {"id": "", "abbrev": "parity", "description": "parity",
                "counter": 0, "enabled": True, "priority": "normal",
                "folder": None, "fileFilter": None, "language": None,
                "created": 0}
        # 51304660561 docker log: Invalid priority: normal; id ""
        # fails decode. id required non-empty, priority low/high.
        bodies = [
            {"source": {**full, "id": None, "priority": "low"}, "tags": []},
            {"source": {"id": None, "abbrev": "parity",
                        "description": "parity", "enabled": True,
                        "priority": "low"}, "tags": []},
            {"source": {**full, "id": "ParitySrc1A-ParitySrc2B-ParitySrc3C-ParitySrc4D", "priority": "low"},
             "tags": []},
            {"source": {**full, "id": "ParitySrc1A-ParitySrc2B-ParitySrc3C-ParitySrc4E", "priority": "high"},
             "tags": []},
            {"source": {**full, "id": "ParitySrc1A-ParitySrc2B-ParitySrc3C-ParitySrc4F", "priority": "high",
                        "folder": "", "fileFilter": "", "language": ""},
             "tags": []},
            {"source": full, "tags": []},
            {"source": {**full, "folder": "", "fileFilter": "",
                        "language": ""}, "tags": []},
            full,
            {"source": {"abbrev": "parity", "enabled": True,
                        "priority": "normal"}, "tags": []},
            {"source": {"name": "parity", "abbrev": "parity",
                        "enabled": True, "priority": "normal"}, "tags": []},
            {"name": "parity", "abbrev": "parity", "enabled": True,
             "priority": "normal", "tags": []},
            {"source": {"abbrev": "parity", "description": "parity",
                        "enabled": True, "priority": "low",
                        "counter": 0, "created": 0}, "tags": []},
        ]
        for body in bodies:
            code, d = c.json("POST", "/api/v1/sec/source", body)
            print("create source try", code, str(d)[:300], flush=True)
            code2, d2 = c.json("GET", "/api/v1/sec/source")
            print("sources after", code2, str(d2)[:600], flush=True)
            src = next((s for s in parse_sources(d2)
                        if s.get("abbrev") == "parity"
                        or s.get("name") == "parity"), None)
            if src:
                break
    sid = (src or {}).get("id")
    if not sid:
        raise RuntimeError("docspell seed gate: source create failed "
                           "(see ladder log)")
    _state["source_id"] = sid
    print("source ready (id len", len(str(sid)), ")", flush=True)
    return get()

def get():
    c = auth_client()
    items = _items(c)
    names = [it.get("name") for it in items]
    print("raw item names", names, flush=True)
    if not names:
        return {"item_name_kind": None}
    name = names[-1] or ""
    if name == PDF_NAME or name == PDF_NAME[:-4]:
        kind = "filename"
    elif "primary" in name or any(ch.isdigit() for ch in name):
        kind = "document-id-derived"
    else:
        kind = f"other:{name}"
    return {"item_name_kind": kind}

def _clickables(r):
    out = []
    for n in nodes(r):
        if n.get("clickable") == "true":
            out.append((n.get("text"), n.get("content-desc"),
                        n.get("resource-id"), n.get("class"),
                        n.get("bounds")))
    print("CLICKABLES", out, flush=True)
    return out

def configure_target(tag):
    """Add upload target: empty list screen has only title text; the
    add affordance is an unlabeled FAB (bottom-right) or overflow menu
    (top-right). Dump every clickable, tap FAB-corner first."""
    url = f"{APP_URL}/api/v1/open/upload/item/{_state['source_id']}"
    r = dump(tag + "-target0"); print("TARGET UI", texts(r), flush=True)
    _clickables(r)
    if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        pass
    elif not try_tap(["add", "fab", "new"],
                     ["Add", "New", "Add target", "New target"],
                     tag + "-add-target"):
        # FAB is bottom-right; overflow is top-right. Try FAB coords
        # from the clickable list, else fixed pixel_6 FAB position.
        cands = [n for n in nodes(r) if n.get("clickable") == "true"]
        fab = None
        for n in cands:
            x, y = center(n)
            if x > 800 and y > 1800:
                fab = n
        if fab is not None:
            print("tapping FAB candidate", fab.get("bounds"), flush=True)
            tap_node(fab)
        else:
            print("no FAB candidate, tapping 945,2190", flush=True)
            adb("shell", "input", "tap", "945", "2190")
        time.sleep(2)
    r = dump(tag + "-target-form")
    print("TARGET FORM UI", texts(r), flush=True); _clickables(r)
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        # maybe overflow menu first: top-right, then Add/Settings item
        adb("shell", "input", "tap", "1000", "170"); time.sleep(2)
        r = dump(tag + "-target-menu")
        print("TARGET MENU UI", texts(r), flush=True); _clickables(r)
        try_tap([], ["Add", "New", "Add target", "Settings"],
                tag + "-menu-add")
        time.sleep(2)
        r = dump(tag + "-target-form2")
        print("TARGET FORM2 UI", texts(r), flush=True); _clickables(r)
    if not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        raise RuntimeError(f"docspell target gate: no URL field after "
                           f"FAB/menu ui={texts(r)}")
    # name field first if two edits, URL field is the one labelled URL
    try:
        set_field(["url", "address", "target"],
                  ["URL", "Url", "Address", "Target"], url, tag + "-url")
    except Exception as e:
        print("url field by label miss", e, flush=True)
        edits = [n for n in nodes(dump(tag + "-url-probe"))
                 if "EditText" in n.get("class", "")]
        tap_node(edits[-1]); time.sleep(0.8)
        clear_field(); type_value(url)
    hide_kb(); dump(tag + "-target-filled")
    tap_any(["save", "done", "ok"], ["Save", "Done", "OK", "Add"],
            tag + "-target-save")
    time.sleep(3); dump(tag + "-target-saved")

def push_pdf(tag):
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "evidence")
    os.makedirs(d, exist_ok=True)
    pdf = os.path.join(d, PDF_NAME)
    with open(pdf, "wb") as f:  # minimal 1-page PDF
        f.write(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
                b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
                b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>"
                b"endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")
    adb("shell", "mkdir", "-p", "/sdcard/Download")
    r = adb("push", pdf, f"/sdcard/Download/{PDF_NAME}")
    print("push pdf", r.stdout, r.stderr, flush=True)
    adb("shell", "am", "broadcast", "-a",
        "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
        "-d", f"file:///sdcard/Download/{PDF_NAME.replace(' ', '%20')}")

def do_task(tag, second=False):
    push_pdf(tag)
    # Files app -> Download -> long-press/share PDF -> Docspell Share
    adb("shell", "am", "start", "-a", "android.intent.action.VIEW",
        "-d", "content://com.android.externalstorage.documents/root/primary",
        "-t", "vnd.android.document/root")
    time.sleep(3); r = dump(tag + "-files")
    print("FILES UI", texts(r), flush=True)
    try_tap([], ["Download", "Downloads"], tag + "-download")
    time.sleep(2); dump(tag + "-download-open")
    long_press_text(PDF_NAME, tag + "-pdf-lp")
    dump(tag + "-pdf-menu")
    tap_any([], ["Share", "Share via"], tag + "-share")
    time.sleep(2); dump(tag + "-chooser")
    tap_any([], ["Docspell Share", "Docspell"], tag + "-pick-docspell")
    time.sleep(3); r = dump(tag + "-upload-screen")
    print("UPLOAD UI", texts(r), flush=True); _clickables(r)
    dump(tag + "-before-save")
    try_tap(["upload", "send", "share", "ok"],
            ["Upload", "Send", "Share", "OK", "parity"], tag + "-upload")
    time.sleep(5); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    configure_target(tag)
    do_task(tag, second=second)
    # joex processing wait: poll search up to 3min
    after = get()
    for i in range(18):
        if after.get("item_name_kind"):
            break
        time.sleep(10); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
