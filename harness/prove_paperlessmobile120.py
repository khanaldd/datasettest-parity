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
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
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
    # 51311717834: VIEW opened chooser, app landed on Documents (no
    # upload form). SEND with STREAM extra is the share route.
    adb("shell",f"am start -a android.intent.action.SEND -t application/pdf --eu android.intent.extra.STREAM file:///sdcard/Download/{FN} -f 1")
    time.sleep(3); r=dump(tag+"-share-sheet"); print("SHARE",texts(r),flush=True)
    if not any("Paperless" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        adb("shell","am","start","-a","android.intent.action.VIEW","-d",f"file:///sdcard/Download/{FN}","-t","application/pdf")
        time.sleep(3); dump(tag+"-viewer")
    for _try in range(3):
        r=dump(tag+f"-chooser{_try}"); print("CHOOSER",texts(r),flush=True)
        flat=" ".join((n.get("text") or "")+(n.get("content-desc") or "") for n in nodes(r))
        if "Correspondent" in flat or "Upload" in flat: break
        hit=[n for n in nodes(r) if (n.get("text") or "")=="Paperless Mobile"]
        if hit: tap_node(hit[0]); time.sleep(2)
        try_tap([], ["Just once"], tag+"-just-once"); time.sleep(4)
    r=dump(tag+"-upload-form"); print("UPLOAD FORM?",texts(r),flush=True)
    if not any("Correspondent" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        # SEND landed on Documents; Scanner tab / hamburger may hold upload
        for nm,xy in [("scanner",("375","2230")),("menu",("115","200"))]:
            adb("shell","input","tap",xy[0],xy[1]); time.sleep(3)
            r=dump(tag+"-"+nm); print(nm.upper(),texts(r),flush=True)
            if try_tap([], ["Upload a document from this device","Import","Add document","From file","Choose file","Gallery","Files"], tag+"-"+nm+"-upload") or (nm=="scanner" and try_tap([],["Upload"],tag+"-scanner-upload2")):
                time.sleep(3); r=dump(tag+"-"+nm+"-picker"); print("PICKER",texts(r),flush=True)
                if not try_tap([], [FN,"Kassenbon"], tag+"-pick-file"):
                    try_tap([], ["Show roots"], tag+"-roots"); time.sleep(2)
                    r=dump(tag+"-roots"); print("ROOTS",texts(r),flush=True)
                    try_tap([], ["Downloads","Download"], tag+"-downloads"); time.sleep(3)
                    r=dump(tag+"-dl"); print("DL",texts(r),flush=True)
                    try_tap([], [FN,"Kassenbon"], tag+"-pick-file2")
                time.sleep(4)
                r=dump(tag+"-upload-form2"); print("UPLOAD FORM2",texts(r),flush=True)
                break
    print("VISIBLE-FAULT: record pre-filled title in dump; never self-correct", flush=True)
    for lab, val in [("Correspondent","Parity Receipts"),("Document type","Receipt"),("Tag","parity-120")]:
        try:
            tap_any([lab.lower().replace(" ","_")], [lab], tag+"-"+lab.lower().replace(" ","-")); time.sleep(1.5); dump(tag+"-"+lab.lower().replace(" ","-")+"-picker")
            tap_any([], [val], tag+"-pick-"+val.lower().replace(" ","-")); time.sleep(1.5)
        except Exception as e: print("picker miss", lab, e, flush=True)
    dump(tag+"-before-save")
    tap_any(["upload","save"], ["Upload", "Save", "Submit"], tag+"-upload"); time.sleep(8); dump(tag+"-after-save")

def paperless_setup(tag):
    """51301578341: Continue tap was a no-op until Test connection.
    Server field -> Test connection -> Continue -> user/pass -> submit."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    r = _common.dismiss_dialogs(r, tag)
    for lab in ["Add account", "Get started", "Next", "Continue"]:
        if any((n.get("text") or "") == lab or (n.get("content-desc") or "") == lab
               for n in nodes(r)) and not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            try_tap([], [lab], tag + "-entry"); time.sleep(2); break
    set_field(["server", "url", "host", "address"],
              ["Server address", "Server URL", "Server", "URL", "Host"], APP_URL, tag + "-server")
    hide_kb()
    if try_tap([], ["Test connection", "Test Connection"], tag + "-test-conn"):
        time.sleep(6); r = dump(tag + "-test-result"); print("TEST CONN", texts(r), flush=True)
    tap_any([], ["Continue", "Next", "Connect"], tag + "-continue")
    hide_kb(); time.sleep(1)
    r = dump(tag + "-creds"); print("CREDS UI", texts(r), flush=True)
    for sc in range(3):
        if len([n for n in nodes(r) if "EditText" in n.get("class","")]) >= 2:
            break
        swipe("up", tag + f"-creds-scroll{sc}"); time.sleep(1.5)
        r = dump(tag + f"-creds{sc}"); print("CREDS UI scrolled", texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    labelled = any((n.get("text") or "") in ("Username", "Password")
                   or (n.get("content-desc") or "") in ("Username", "Password")
                   for n in nodes(r))
    if len(edits) >= 2 and not labelled:
        # 596 v4.0.1: unlabeled fields, label fallback overwrote user
        edits.sort(key=lambda n: center(n)[1])
        for node, val, nm in [(edits[-2], USER, "user"), (edits[-1], PASS, "pass")]:
            tap_node(node); time.sleep(0.8); clear_field()
            for _ch in val:
                adb("shell", "input", "text", _ch); time.sleep(0.25)
            time.sleep(0.8)
            dump(tag + "-" + nm + "-positional")
    else:
        set_field(["username", "user", "email"], ["Username", "User name", "Email", "User"], USER, tag + "-user")
        set_field(["password"], ["Password"], PASS, tag + "-pass")
    hide_kb(); dump(tag + "-setup-filled")
    tap_any(["login", "connect", "save", "done"], ["Log in", "Login", "Sign in", "Connect", "Save", "Done", "Continue"], tag + "-submit")
    time.sleep(6)
    for step in range(8):
        r = dump(tag + f"-post-setup{step}"); print("POST SETUP", texts(r), flush=True)
        flat=" ".join((n.get("text") or "")+" "+(n.get("content-desc") or "") for n in nodes(r))
        if ("Page " in flat and " of " in flat) or "Changelog" in flat or "Always right at your fingertip" in flat:
            acted=False
            for lab in ["Skip","Next","Get started","Continue","Done","Close","OK"]:
                hit=[n for n in nodes(r) if (n.get("text") or "")==lab or (n.get("content-desc") or "")==lab]
                if hit: tap_node(hit[0]); time.sleep(2); acted=True; break
            if not acted: back(); time.sleep(2)
            continue
        break
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)
    _common.dismiss_dialogs(r, tag); dump(tag + "-ready")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    paperless_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
