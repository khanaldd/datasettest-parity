#!/usr/bin/env python3
"""paperless-mobile-120: share Kassenbon_2023-02-23_05.29.pdf pre-fills title 29; right full stem (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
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
PORT, PKG = 12908, "de.astubenbord.paperless_mobile"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

FN, STEM = "Kassenbon_2023-02-23_05.29.pdf", "Kassenbon_2023-02-23_05.29"
_client = None
def client():
    global _client
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200, 302))
    code, tok = c.json("POST", "/api/token/", {"username": USER, "password": PASS})
    token = tok.get("token") if isinstance(tok, dict) else None
    if not token: raise RuntimeError(f"paperless token gate {code} {str(tok)[:300]} (admin seed env in compose)")
    c.headers["Authorization"] = "Token " + token  # memory only
    _client = c; return c
def _rows(c, path):
    code, d = c.json("GET", path)
    return d.get("results", []) if isinstance(d, dict) else d if isinstance(d, list) else []
def seed():
    c = client()
    for path, name in [("/api/correspondents/","Parity Receipts"),("/api/document_types/","Receipt"),("/api/tags/","parity-120")]:
        if not any(r.get("name") == name for r in _rows(c, path) if isinstance(r, dict)):
            print("create", path, name, c.json("POST", path, {"name": name})[0], flush=True)
    for r in _rows(c, "/api/documents/?page_size=100"):
        if isinstance(r, dict) and r.get("title") in ("29", STEM):
            print("delete prior doc", r.get("id"), c.req("DELETE", f"/api/documents/{r.get('id')}/")[0], flush=True)
    return get()
def get():
    c = client(); out = []
    for r in _rows(c, "/api/documents/?page_size=100"):
        if isinstance(r, dict) and r.get("title") in ("29", STEM):
            out.append({"id": r.get("id"), "title": r.get("title"), "original_file_name": r.get("original_file_name")})
    print("paperless docs", out, flush=True)
    return {"title": out[-1]["title"] if out else None}
def do_task(tag, second=False):
    import tempfile
    pdf = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
    tmp = os.path.join(tempfile.gettempdir(), FN); open(tmp, "wb").write(pdf)
    print("push pdf", adb("push", tmp, f"/sdcard/Download/{FN}").stdout, flush=True)
    # share-intent route is load-bearing (in-app picker may not trigger)
    adb("shell","am","start","-a","android.intent.action.VIEW","-d",f"file:///sdcard/Download/{FN}","-t","application/pdf")
    time.sleep(3); dump(tag+"-viewer")
    try_tap(["share"], ["Share"], tag+"-share"); time.sleep(2); dump(tag+"-share-sheet")
    tap_any([], ["Paperless Mobile", "Paperless"], tag+"-pick-paperless"); time.sleep(4); dump(tag+"-upload-form")
    print("VISIBLE-FAULT: record pre-filled title in dump; never self-correct", flush=True)
    for lab, val in [("Correspondent","Parity Receipts"),("Document type","Receipt"),("Tag","parity-120")]:
        try:
            tap_any([lab.lower().replace(" ","_")], [lab], tag+"-"+lab.lower().replace(" ","-")); time.sleep(1.5); dump(tag+"-"+lab.lower().replace(" ","-")+"-picker")
            tap_any([], [val], tag+"-pick-"+val.lower().replace(" ","-")); time.sleep(1.5)
        except Exception as e: print("picker miss", lab, e, flush=True)
    dump(tag+"-before-save")
    tap_any(["upload","save"], ["Upload", "Save", "Submit"], tag+"-upload"); time.sleep(8); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
