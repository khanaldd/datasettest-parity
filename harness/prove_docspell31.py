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

def _login(c):
    for account in ("parity/parity", "parity"):
        code, d = c.json("POST", "/api/v1/open/auth/login",
                         {"account": account, "password": PASS})
        print("docspell login", account, code, flush=True)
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

def seed():
    c = client()
    if not _login(c):
        # 51294149946: /open/signup 404. Verified route is
        # POST /api/v1/open/signup/register {collectiveName, login}.
        code, d = c.json("POST", "/api/v1/open/signup/register",
                         {"collectiveName": "parity", "login": "parity",
                          "password": PASS})
        print("docspell signup", code, str(d)[:300], flush=True)
        if not _login(c):
            raise RuntimeError("docspell seed gate: signup+login failed "
                               "(SIGNUP mode open in compose?)")
    c = auth_client()
    # delete prior Parity items so readback is this arm only
    code, d = c.json("GET", "/api/v1/sec/item/search?q=Parity")
    print("item search before", code, str(d)[:500], flush=True)
    groups = (d.get("groups") if isinstance(d, dict) else []) or []
    for g in groups:
        for it in g.get("items", []) if isinstance(g, dict) else []:
            if it.get("id"):
                print("delete item", it["id"],
                      c.req("DELETE", f"/api/v1/sec/item/{it['id']}")[0],
                      flush=True)
    # upload Source (id kept in memory only, never in files/logs)
    code, d = c.json("GET", "/api/v1/sec/source")
    print("sources", code, str(d)[:300], flush=True)
    src = None
    rows = d if isinstance(d, list) else (d.get("items") or []) if isinstance(d, dict) else []
    for r in rows:
        if isinstance(r, dict) and r.get("name") == "parity":
            src = r
    if not src:
        code, d = c.json("POST", "/api/v1/sec/source",
                         {"name": "parity", "enabled": True,
                          "priority": "normal"})
        print("create source", code, "keys",
              list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
        src = d if isinstance(d, dict) else None
    sid = (src or {}).get("id")
    if not sid:
        raise RuntimeError("docspell seed gate: source create failed "
                           "(see source dumps)")
    _state["source_id"] = sid
    print("source ready (id len", len(str(sid)), ")", flush=True)
    return get()

def get():
    c = auth_client()
    code, d = c.json("GET", "/api/v1/sec/item/search?q=Parity")
    print("item search", code, str(d)[:1200], flush=True)
    names = []
    groups = (d.get("groups") if isinstance(d, dict) else []) or []
    for g in groups:
        for it in g.get("items", []) if isinstance(g, dict) else []:
            names.append(it.get("name"))
    return {"item_names": names,
            "item_name": names[0] if names else None}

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
        if after["item_names"]:
            break
        time.sleep(10); after = get()
    print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
