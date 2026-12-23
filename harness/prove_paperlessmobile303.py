#!/usr/bin/env python3
"""paperless-mobile-303 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A 15.
Bug: inbox mark-seen unsets owner. Right: owner retained, inbox tag removed.
Seed doc owner=test user + inbox tag; reset fields each arm.
Gate: edit-save must preserve owner before swipe (else record, swipe-only)."""
import os, sys, time, uuid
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

PORT, PKG = 12501, "de.astubenbord.paperless_mobile"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE, NEW_TITLE = "invoice-parity303", "Parity303 electricity invoice"
_client, _ids = None, {}

def client():
    global _client
    if _client:
        return _client
    c = Client(BASE); wait_health(c, "/", want=(200, 302))
    code, tok = c.json("POST", "/api/token/",
                       {"username": USER, "password": PASS})
    token = tok.get("token") if isinstance(tok, dict) else None
    if not token:
        raise RuntimeError(f"paperless token gate {code} {str(tok)[:300]}")
    c.headers["Authorization"] = f"Token {token}"  # memory only
    _client = c
    return c

def _find(c, path, name):
    code, data = c.json("GET", path)
    rows = data.get("results", data) if isinstance(data, dict) else data
    for r in rows if isinstance(rows, list) else []:
        if isinstance(r, dict) and r.get("name") == name:
            return r
    return None

def _doc(c):
    code, data = c.json("GET", "/api/documents/?title__icontains=parity303")
    rows = data.get("results", []) if isinstance(data, dict) else []
    for r in rows:
        if "parity303" in (r.get("title") or "").lower():
            return r
    return rows[0] if rows else None

def seed():
    c = client()
    for path, name, extra in [
            ("/api/correspondents/", "Parity Energy", {}),
            ("/api/document_types/", "Invoice", {}),
            ("/api/tags/", "household", {}),
            ("/api/tags/", "inbox", {"is_inbox_tag": True})]:
        if not _find(c, path, name):
            print("create", path, name,
                  c.json("POST", path, {"name": name, **extra})[0], flush=True)
    _ids["corr"] = _find(c, "/api/correspondents/", "Parity Energy")["id"]
    _ids["type"] = _find(c, "/api/document_types/", "Invoice")["id"]
    _ids["household"] = _find(c, "/api/tags/", "household")["id"]
    _ids["inbox"] = _find(c, "/api/tags/", "inbox")["id"]
    code, users = c.json("GET", "/api/users/")
    rows = users.get("results", users) if isinstance(users, dict) else users
    me = [u for u in rows if u.get("username") == USER]
    _ids["owner"] = me[0]["id"] if me else None
    print("seed ids", _ids, flush=True)
    if _ids["owner"] is None:
        raise RuntimeError("seed gate: test user id not found")
    doc = _doc(c)
    if not doc:
        boundary = uuid.uuid4().hex
        # 51444339424: opening seeded minimal PDF kills emulator
        # (device offline). Seed a PNG image document instead.
        import struct, zlib
        def _chunk(t, d):
            c = struct.pack(">I", len(d)) + t + d
            return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
        w, h = 800, 1000
        raw = b"".join(b"\x00" + b"\xff\xff\xff" * w for _ in range(h))
        png = (b"\x89PNG\r\n\x1a\n"
               + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
               + _chunk(b"IDAT", zlib.compress(raw))
               + _chunk(b"IEND", b""))
        body = (f"--{boundary}\r\nContent-Disposition: form-data; "
                f'name="document"; filename="invoice-parity303.png"\r\n'
                "Content-Type: image/png\r\n\r\n").encode() + png + \
               (f"\r\n--{boundary}\r\nContent-Disposition: form-data; "
                f'name="title"\r\n\r\n{TITLE}\r\n--{boundary}--\r\n').encode()
        print("upload", c.req("POST", "/api/documents/post_document/", body,
              {"Content-Type": f"multipart/form-data; boundary={boundary}"})[0],
              flush=True)
        for _ in range(24):
            time.sleep(5); doc = _doc(c)
            if doc:
                break
    if not doc:
        raise RuntimeError("seed gate: document not consumed/found")
    code, out = c.json("PATCH", f"/api/documents/{doc['id']}/",
                       {"title": TITLE, "correspondent": None,
                        "document_type": None, "created": "2023-11-10",
                        "tags": [_ids["inbox"]], "owner": _ids["owner"]})
    print("reset doc", doc["id"], code, flush=True)
    return get()

def get():
    c = client(); doc = _doc(c)
    if not doc:
        return {"owner": None}
    code, d = c.json("GET", f"/api/documents/{doc['id']}/")
    d = d if isinstance(d, dict) else doc
    print("paperless303 doc", {k: d.get(k) for k in
          ("id","title","owner","tags","correspondent","document_type")},
          "seed owner", _ids.get("owner"), flush=True)
    if d.get("owner") is None: return {"owner": None}
    return {"owner": "test user id retained"
            if d.get("owner") == _ids.get("owner") else f"owner {d.get('owner')}"}

def pick(tag, field_labels, option):
    if try_tap([], field_labels, tag + "-open"):
        time.sleep(2); dump(tag + "-list")
        try_tap([], [option], tag + "-pick"); time.sleep(1.5)
        dump(tag + "-picked")

def _fresh(tag):
    state = adb("get-state").stdout.strip()
    print("device state", tag, state, flush=True)
    if state != "device":
        raise RuntimeError(f"emulator offline at {tag}: {state}")
    for i in range(2):
        adb("shell", "rm", "-f", "/sdcard/w.xml")
        out = adb("shell", "uiautomator", "dump", "/sdcard/w.xml")
        print("uiautomator", tag, out.stdout, out.stderr, flush=True)
        r = dump(tag if i == 0 else f"{tag}-r{i}")
        if texts(r):
            return r
        time.sleep(2)
    return r

def do_task(tag, second=False):
    # 51458252829: Inbox card tap opens viewer and kills emulator
    # (device offline) even for PNG doc. Documents tab opens
    # overview (cf 596) with Edit, no viewer.
    r0 = dump(tag + "-home")
    tab = [n for n in nodes(r0) if (n.get("content-desc") or "").startswith("Documents")]
    if tab:
        tap_node(tab[-1])
    else:
        adb("shell", "input", "tap", "324", "2232")
    time.sleep(3)
    r = dump(tag + "-documents-open"); print("DOCS", texts(r), flush=True)
    hit = [n for n in nodes(r) if TITLE in ((n.get("text") or "") + (n.get("content-desc") or "")) and "EditText" not in n.get("class", "")]
    # Opening doc kills emulator (api33+34). Long-press row for
    # selection/edit menu without viewer first.
    if hit:
        _x, _y = center(hit[0])
        adb("shell", "input", "swipe", str(_x), str(_y), str(_x), str(_y), "900")
    else:
        adb("shell", "input", "swipe", "540", "716", "540", "716", "900")
    time.sleep(3)
    r = _fresh(tag + "-doc-longpress"); print("DOC LONGPRESS", texts(r), flush=True)
    if not try_tap(["edit"], ["Edit"], tag + "-edit-menu"):
        # fall back to opening doc (may kill emulator; recorded)
        if hit:
            tap_node(hit[0])
        else:
            tap_any([], [TITLE], tag + "-doc")
        time.sleep(4)
    r = _fresh(tag + "-doc-open"); print("DOC OPEN", texts(r), flush=True)
    if not try_tap(["edit"], ["Edit"], tag + "-edit"):
        for _px, _py in [(912, 190), (864, 190), (960, 190), (1000, 190), (912, 260)]:
            print("edit coord tap", _px, _py, flush=True)
            adb("shell", "input", "tap", str(_px), str(_py)); time.sleep(3)
            r = _fresh(tag + "-form-probe"); print("FORM PROBE", texts(r), flush=True)
            if texts(r):
                break
    r = _fresh(tag + "-form"); print("FORM", texts(r), flush=True)
    set_field(["title"], ["Title"], NEW_TITLE, tag + "-title")
    pick(tag + "-corr", ["Correspondent"], "Parity Energy")
    pick(tag + "-type", ["Document type", "Type"], "Invoice")
    pick(tag + "-tags", ["Tags", "Tag"], "household")
    if try_tap([], ["Created", "Created date", "Date"], tag + "-date-open"):
        time.sleep(2); dump(tag + "-date-picker")
        try:
            set_field(["date"], ["Date", "Created"], "2023-11-01",
                      tag + "-date-typed")
        except Exception as e:
            print("typed date miss (picker explore-lock)", e, flush=True)
            try_tap([], ["1"], tag + "-date-1")
        dump(tag + "-before-save-date")
        try_tap([], ["OK", "Done", "Set"], tag + "-date-ok"); time.sleep(1.5)
    dump(tag + "-before-save-edits")
    tap_any(["save", "done"], ["Save", "Done"], tag + "-save")
    time.sleep(5); dump(tag + "-after-save-edits")
    print(tag, "owner after edit-save (gate)", get(), flush=True)
    back(); time.sleep(2)
    tap_any([], ["Inbox"], tag + "-inbox2"); time.sleep(3)
    dump(tag + "-inbox-again")
    dump(tag + "-before-save")
    if second:  # alt route: "All seen" button (long-press killed
        # emulator 51440405595/51442443329)
        if not try_tap([], ["All seen"], tag + "-all-seen"):
            swipe("left", tag + "-swipe-fallback")
    else:  # BUG STEP: swipe left to mark as seen
        r = dump(tag + "-swipe-probe"); f = find(r, substr=NEW_TITLE)
        if not f:
            raise RuntimeError(f"inbox doc not found ui={texts(r)}")
        x, y = center(f[0])
        adb("shell", "input", "swipe", "950", str(y), "150", str(y), "300")
        time.sleep(2)
    dump(tag + "-after-save"); time.sleep(4); dump(tag + "-settled")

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
    time.sleep(6)
    hide_kb()
    if try_tap([], ["Test connection", "Test Connection"], tag + "-test-conn"):
        time.sleep(6); r = dump(tag + "-test-result"); print("TEST CONN", texts(r), flush=True)
    tap_any([], ["Continue", "Next", "Connect"], tag + "-continue")
    hide_kb(); time.sleep(1)
    r = dump(tag + "-creds"); print("CREDS UI", texts(r), flush=True)
    for sc in range(6):
        if len([n for n in nodes(r) if "EditText" in n.get("class","")]) >= 2:
            break
        adb("shell","input","swipe","540","1800","540","600","300"); time.sleep(1.5)
        r = dump(tag + f"-creds{sc}"); print("CREDS UI scrolled", texts(r), flush=True)
    # 51311728815: v3.1.1 server screen has 1 EditText + Sign In;
    # user/pass appear only after Sign In. Tap it, re-dump.
    for _try in range(3):
        _ed=[n for n in nodes(r) if "EditText" in n.get("class","")]
        _lab=any((n.get("text") or "") in ("Username","Password") or (n.get("content-desc") or "") in ("Username","Password") for n in nodes(r))
        if len(_ed)>=2 or _lab: break
        if not try_tap([], ["Sign In","Sign in","Continue","Next"], tag+"-advance"): break
        time.sleep(4); r=dump(tag+"-creds-adv"); print("CREDS ADV",texts(r),flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if len(edits)<2 and not any((n.get("text") or "") in ("Username","Password") for n in nodes(r)):
        # Sign In disabled: tap server field, IME done, retry advance
        if edits: tap_node(edits[0]); time.sleep(1)
        adb("shell","input","keyevent","66"); time.sleep(3)
        r=dump(tag+"-creds-adv2"); print("CREDS ADV2",texts(r),flush=True)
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
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    paperless_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
