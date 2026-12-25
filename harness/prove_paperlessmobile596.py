#!/usr/bin/env python3
"""paperless-mobile-596 prove. CONTINUE-8B: server TZ UTC (compose), emulator Australia/Perth + en-AU, ui_settings iso-8601. Prior full 51447762792 buggy 0/3 wrong with server TZ Perth masking buggy toUtc() serialization (PR #550 fix: toIso8601String local). (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 14.
Bug: GMT+8 (Australia/Perth) edit saves created previous day 2026-03-25.
Right: 2026-03-26. Seed via API (correspondent/type/doc, created 2026-03-26 (reporter doc dated Mar 26, edited to 03/26/2026),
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
    # Report condition: server configured ISO8601 date format.
    for meth, body in [("PATCH", {"settings": {"date_format": "iso-8601"}}),
                       ("POST", {"settings": {"date_format": "iso-8601"}})]:
        code, out = c.json(meth, "/api/ui_settings/", body)
        print("ui_settings", meth, code, str(out)[:300], flush=True)
        if code in (200, 201):
            break
    code, out = c.json("GET", "/api/ui_settings/")
    print("ui_settings GET", code, str(out)[:400], flush=True)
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
                       {"title": TITLE, "created": "2026-03-26",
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
    # 51311740287: "Documents" substring hit Search documents bar; tap
    # bottom-nav tab desc/coords, then doc row (non-EditText) directly.
    r=dump(tag+"-home"); print("HOME",texts(r),flush=True)
    tab=[n for n in nodes(r) if (n.get("content-desc") or "").startswith("Documents")]
    if tab: tap_node(tab[-1])
    else: adb("shell","input","tap","324","2232")
    time.sleep(3); r=dump(tag + "-docs-open"); print("DOCS",texts(r),flush=True)
    for i in range(3):
        hit=[n for n in nodes(r) if TITLE in ((n.get("text") or "")+(n.get("content-desc") or "")) and "EditText" not in n.get("class","")]
        if hit: tap_node(hit[0]); break
        swipe("up",tag+f"-docs-scroll{i}"); time.sleep(2); r=dump(tag+f"-docs{i}")
    else: raise RuntimeError(f"doc row not found ui={texts(r)}")
    time.sleep(3); dump(tag + "-doc-open")
    tap_any(["edit"], ["Edit"], tag + "-edit"); time.sleep(2); dump(tag + "-form")
    set_field(["title"], ["Title"], NEW_TITLE, tag + "-title")
    if try_tap([], ["Correspondent"], tag + "-corr-open"):
        time.sleep(2); dump(tag + "-corr-list")
        try_tap([], ["Harbour Cranes Ltd"], tag + "-corr-pick"); time.sleep(1.5)
    if try_tap([], ["Document type", "Type"], tag + "-type-open"):
        time.sleep(2); dump(tag + "-type-list")
        try_tap([], ["Invoice"], tag + "-type-pick"); time.sleep(1.5)
    r=dump(tag+"-date-row"); print("DATE ROW",texts(r),flush=True)
    if second:
        # Alt route: typed segments. 51435880879 buggy 3/3 saved
        # RIGHT date this way, so this is the second route check.
        segs=[n for n in nodes(r) if "EditText" in n.get("class","") and (n.get("text") or "") in ("03","26","2026")]
        segs.sort(key=lambda n:center(n)[0]); print("segs",[(n.get("text"),n.get("bounds")) for n in segs],flush=True)
        if len(segs)>=2:
            tap_node(segs[1]); time.sleep(0.8)
            adb("shell","input","keycombination","113","29"); time.sleep(0.5)
            adb("shell","input","text","26"); time.sleep(0.8)
            r=dump(tag+"-date-picked"); print("DATE PICKED",texts(r),flush=True)
            hide_kb()
    else:
        # Primary route: calendar picker (icon right of date field,
        # ~965,726 in 51435880879 screenshot). Seed 2026-03-20 so
        # picker opens March 2026; tap day 26, confirm.
        adb("shell","input","tap","965","726"); time.sleep(3)
        r=dump(tag+"-date-picker"); print("DATE PICKER",texts(r),flush=True)
        # 51439942106: substr "26" hit "March 2026" year selector.
        # Day cell desc is "26, Thursday, March 26, 2026".
        hit=[n for n in nodes(r) if (n.get("content-desc") or "").startswith("26,")]
        print("day26 candidates",[(n.get("content-desc"),n.get("bounds")) for n in hit],flush=True)
        if hit: tap_node(hit[0])
        else: raise RuntimeError(f"day 26 cell not found ui={texts(r)}")
        time.sleep(1.5); dump(tag+"-date-picked")
        try_tap([], ["OK", "Done", "Set", "Confirm"], tag+"-date-ok"); time.sleep(1.5)
        r=dump(tag+"-date-after-picker"); print("DATE AFTER PICKER",texts(r),flush=True)
    dump(tag + "-before-save-date")
    dump(tag + "-before-save")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save")

def paperless_setup(tag):
    """51301578341: Continue tap was a no-op until Test connection.
    Server field -> Test connection -> Continue -> user/pass -> submit."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    r = _common.dismiss_dialogs(r, tag)
    for lab in ["Add account", "Get started", "Next", "Continue"]:
        if any((n.get("text") or "") == lab or (n.get("content-desc") or "") == lab
               for n in nodes(r)) and not [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            try_tap([], [lab], tag + "-entry"); time.sleep(2); break
    for _try in range(3):
        set_field(["server", "url", "host", "address"],
                  ["Server address", "Server URL", "Server", "URL", "Host"], APP_URL, tag + "-server")
        hide_kb(); time.sleep(1)
        r = dump(tag + "-server-check"); print("SERVER CHECK", texts(r), flush=True)
        if any(APP_URL in (n.get("text") or "") for n in nodes(r)):
            break
        print("server field wrong, retry", _try, flush=True)
    else:
        raise RuntimeError(f"server field never held {APP_URL}: {texts(r)}")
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
        for node, val, nm in [(edits[0], USER, "user"), (edits[1], PASS, "pass")]:  # 51435880879 fixed v4.3.5 has 3rd API-key field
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
    before = seed(); print(tag, "before", before, flush=True)
    adb("shell", "settings", "put", "global", "auto_time_zone", "0")
    for _cmd in [("cmd","alarm","set-timezone","Australia/Perth"),
                 ("service","call","alarm","3","s16","Australia/Perth"),
                 ("setprop","persist.sys.timezone","Australia/Perth")]:
        print("tz try",_cmd,adb("shell",*_cmd).stdout,adb("shell",*_cmd).stderr,flush=True)
    adb("shell", "settings", "put", "global", "time_zone", "Australia/Perth")
    print("tz check", adb("shell", "getprop", "persist.sys.timezone").stdout,
          adb("shell", "date").stdout, flush=True)
    adb("shell", "setprop", "persist.sys.locale", "en-AU")
    pkg = install_discover(apk, tag, PKG)
    print("locale try", adb("shell", "cmd", "locale", "set-app-locales",
          PKG, "--locales", "en-AU").stdout,
          adb("shell", "cmd", "locale", "get-app-locales", PKG).stdout,
          adb("shell", "getprop", "persist.sys.locale").stdout, flush=True)
    launch(pkg, tag)
    paperless_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
