#!/usr/bin/env python3
"""paperless-mobile-596 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 14.
Bug: GMT+8 (Australia/Perth) edit saves created previous day 2026-03-25.
Right: 2026-03-26. Seed via API (correspondent/type/doc, created 2026-03-20,
unset correspondent/type), reset fields each arm. Check GET /api/documents/."""
import os, sys, time, json, urllib.request, uuid
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(3):
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("aerr_wait")]
        if not hit:
            break
        print("dismissing ANR dialog via Wait at", tag, flush=True)
        tap_node(hit[0]); time.sleep(3); r = dump(tag + "-anr-wait")
    return _orig_dismiss_dialogs(r, tag, rounds=rounds)
_common.dismiss_dialogs = _dismiss_anr
from api import Client, wait_health

PORT, PKG = 12403, "de.astubenbord.paperless_mobile"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE, NEW_TITLE = "Harbour crane invoice", "Harbour crane invoice March"
_client = None

def client():
    global _client
    if _client:
        return _client
    c = Client(BASE); wait_health(c, "/", want=(200, 302))
    code, tok = c.json("POST", "/api/token/", {"username": USER, "password": PASS})
    token = tok.get("token") if isinstance(tok, dict) else None
    if not token:
        raise RuntimeError(f"paperless token gate: {code} {str(tok)[:300]}")
    c.headers["Authorization"] = f"Token {token}"  # in memory, never printed
    _client = c
    return c

def _find(c, path, name):
    code, data = c.json("GET", path)
    rows = data.get("results", data) if isinstance(data, dict) else data
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and r.get("name") == name:
            return r.get("id")
    return None

def _doc(c):
    code, data = c.json("GET", f"/api/documents/?title__icontains=Harbour%20crane")
    rows = data.get("results", []) if isinstance(data, dict) else []
    for r in rows:
        if r.get("title") in (TITLE, NEW_TITLE):
            return r
    return rows[0] if rows else None

def seed():
    c = client()
    for path, name in [("/api/correspondents/", "Harbour Cranes Ltd"),
                       ("/api/document_types/", "Invoice")]:
        if not _find(c, path, name):
            print("create", path, c.json("POST", path, {"name": name})[0], flush=True)
    doc = _doc(c)
    if not doc:
        boundary = uuid.uuid4().hex
        pdf = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
               b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
               b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\n"
               b"trailer<</Root 1 0 R>>\n%%EOF\n")
        body = (f"--{boundary}\r\nContent-Disposition: form-data; "
                f'name="document"; filename="harbour.pdf"\r\n'
                "Content-Type: application/pdf\r\n\r\n").encode() + pdf + \
               (f"\r\n--{boundary}\r\nContent-Disposition: form-data; "
                f'name="title"\r\n\r\n{TITLE}\r\n--{boundary}--\r\n').encode()
        code, txt = c.req("POST", "/api/documents/post_document/", body,
                          {"Content-Type": f"multipart/form-data; boundary={boundary}"})
        print("upload doc", code, txt[:300], flush=True)
        for _ in range(24):
            time.sleep(5); doc = _doc(c)
            if doc:
                break
    if not doc:
        raise RuntimeError("seed gate: document not consumed/found")
    code, out = c.json("PATCH", f"/api/documents/{doc['id']}/",
                       {"title": TITLE, "created": "2026-03-20",
                        "correspondent": None, "document_type": None})
    print("reset doc", doc["id"], code, flush=True)
    return get()

def get():
    c = client(); doc = _doc(c)
    if not doc:
        return {"created": None}
    code, full = c.json("GET", f"/api/documents/{doc['id']}/")
    d = full if isinstance(full, dict) else doc
    print("paperless596 doc", {k: d.get(k) for k in
          ("id","title","correspondent","document_type")}, flush=True)
    return {"created": str(d.get("created"))[:10]}

def do_task(tag, second=False):
    tap_any([], ["Documents", "Harbour invoices"], tag + "-docs"); time.sleep(3)
    dump(tag + "-docs-open")
    set_field(["search"], ["Search"], TITLE, tag + "-search"); time.sleep(3)
    dump(tag + "-results")
    tap_any([], [TITLE], tag + "-doc"); time.sleep(3); dump(tag + "-doc-open")
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2); dump(tag + "-form")
    set_field(["title"], ["Title"], NEW_TITLE, tag + "-title")
    if try_tap([], ["Correspondent"], tag + "-corr-open"):
        time.sleep(2); dump(tag + "-corr-list")
        try_tap([], ["Harbour Cranes Ltd"], tag + "-corr-pick"); time.sleep(1.5)
    if try_tap([], ["Document type", "Type"], tag + "-type-open"):
        time.sleep(2); dump(tag + "-type-list")
        try_tap([], ["Invoice"], tag + "-type-pick"); time.sleep(1.5)
    tap_any([], ["Created", "Created date", "Date"], tag + "-date-open")
    time.sleep(2); dump(tag + "-date-picker")
    try:
        set_field(["date"], ["Date", "Created"], "2026-03-26", tag + "-date-typed")
    except Exception as e:
        print("typed date miss (picker explore-lock)", e, flush=True)
        try_tap([], ["26"], tag + "-date-26")
    dump(tag + "-before-save-date")
    try_tap([], ["OK", "Done", "Set"], tag + "-date-ok"); time.sleep(1.5)
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    adb("shell", "setprop", "persist.sys.timezone", "Australia/Perth")
    adb("shell", "settings", "put", "global", "time_zone", "Australia/Perth")
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
