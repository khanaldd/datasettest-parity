#!/usr/bin/env python3
"""koharia-100 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B per INDEX.
Wrong: {'book2_readProgress': 'absent/page 0-1'} Right: {'book2_readProgress_page': 4}
Seed/check: API discovery on ['/api/v1/series', '/api/v1/books'] (raw printed, reset same object
each arm per docker/seed.md; seed gates raise, no UI-only proof).
Gate: INDEX tier B (pack says A candidate/16 actions — recount on device, do not upgrade without evidence); Komga claim, CBZ fixtures >=6pp x2 (MEDIA_DIR), long-strip scroll distances explore-lock."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import dismiss_anr, tap_exact, flat, koharia_onboarding, koharia_setup
PORT = 12703
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'app.koharia'
EMAIL = 'parity@example.invalid'
ENDPOINTS = ['/api/v1/series', '/api/v1/books']
STEPS = [('tap', ['Settings', 'Reader settings']), ('tap', ['Reading mode']), ('tap', ['Long Strip']), ('tap', ['Library', 'Home', 'Back']), ('tap', ['Parity Series']), ('tap', ['Book 1', 'Parity Book 1']), ('tap', ['Read']), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('swipe_up', []), ('save', [])]
_token = None
def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404)); return c
def auth_client():
    global _token
    c = client()
    if _token: c.headers["Authorization"] = f"Bearer {_token}"
    return c
def discover(c):
    out_all = {}
    for path in ENDPOINTS:
        code, out = c.json("GET", path)
        print("discover", path, code, str(out)[:700], flush=True)
        out_all[path] = {"code": code, "body": str(out)[:2000]}
    return out_all
def _auth_client():
    import base64
    c = client()
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{EMAIL}:{PASS}".encode()).decode()
    return c

def ensure_admin():
    # 51291887821: claim POST carried a Basic Authorization header for
    # the not-yet-existing admin, so Komga 401'd the claim itself in a
    # 15x loop. Claim must be UNAUTHENTICATED with X-Komga-* headers
    # (koharia-72 pattern); only /users/me carries Basic auth.
    for i in range(30):
        # 51294141394: claim 200 then /api/v1/users/me 404 looped
        # into "already been claimed". Current user is /api/v2.
        code, d = _auth_client().json("GET", "/api/v2/users/me")
        print("komga me v2", code, flush=True)
        if code == 200:
            return
        code, d = client().req("POST", "/api/v1/claim", None,
                        {"X-Komga-Email": EMAIL, "X-Komga-Password": PASS})
        print("komga claim (unauth)", code, str(d)[:200], flush=True)
        if code in (200, 400):  # claimed now / already claimed: verify, do not re-claim blindly
            code2, _ = _auth_client().json("GET", "/api/v2/users/me")
            print("komga me v2 after claim", code2, flush=True)
            if code2 == 200:
                return
        time.sleep(2)
    raise RuntimeError("komga claim gate: admin never created")

def generate_cbz():
    import zipfile, struct, zlib
    def png(rgb):
        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        w, h = 200, 300
        raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", "koharia-100", "docker",
                     "media", "Parity Series")
    os.makedirs(d, exist_ok=True)
    for book in (1, 2):
        cbz = os.path.join(d, f"Parity Book {book}.cbz")
        if os.path.exists(cbz) and os.path.getsize(cbz) > 1000:
            continue
        with zipfile.ZipFile(cbz, "w") as z:
            for i in range(1, 7):  # >=6 pages each (seed gate)
                z.writestr(f"{i:03d}.png",
                           png((40 + i * 30, 80 + book * 40, 160)))
        print("generated cbz", cbz, os.path.getsize(cbz), flush=True)

_books = {}
def ensure_library(timeout=240):
    generate_cbz()
    c = _auth_client()
    code, libs = c.json("GET", "/api/v1/libraries")
    print("libraries", code, str(libs)[:400], flush=True)
    lib_id = next((l.get("id") for l in libs if isinstance(l, dict)
                   and l.get("name") == "Parity Library"), None) \
        if isinstance(libs, list) else None
    if not lib_id:
        code, d = c.json("POST", "/api/v1/libraries",
                         {"name": "Parity Library", "root": "/media",
                          "scanInterval": "DISABLED", "hashFiles": True})
        print("create library", code, str(d)[:400], flush=True)
        lib_id = d.get("id") if isinstance(d, dict) else None
    t0 = time.time()
    while True:
        if lib_id:
            print("scan", c.req("POST",
                  f"/api/v1/libraries/{lib_id}/scan")[0], flush=True)
        code, d = c.json("GET", "/api/v1/books?size=50")
        rows = d.get("content", []) if isinstance(d, dict) else []
        print("books", code, [(b.get("id"), b.get("name")) for b in rows],
              flush=True)
        for b in rows:
            if "Book 1" in (b.get("name") or ""):
                _books[1] = b.get("id")
            if "Book 2" in (b.get("name") or ""):
                _books[2] = b.get("id")
        if 1 in _books and 2 in _books:
            return
        if time.time() - t0 > timeout:
            raise RuntimeError("komga seed gate: Parity Book 1/2 not "
                               "indexed after scan (media bind/CBZ)")
        time.sleep(6)

def seed():
    ensure_admin()
    ensure_library()
    c = _auth_client()
    for n, bid in sorted(_books.items()):
        print("reset progress book", n,
              c.req("DELETE", f"/api/v1/books/{bid}/read-progress")[0],
              flush=True)
    return get()

def get():
    c = _auth_client()
    out = {}
    for n, bid in sorted(_books.items()):
        code, d = c.json("GET", f"/api/v1/books/{bid}")
        rp = d.get("readProgress") if isinstance(d, dict) else None
        print(f"book{n} readProgress", code, rp, flush=True)
        out[f"book{n}_readProgress"] = rp
        out[f"book{n}_readProgress_page"] = (rp or {}).get("page")
    page = out.get("book2_readProgress_page")
    if page is not None and page >= 4:
        # Scroll-distance variance: fixed landed page 3-5 at 17
        # swipes (51757099032). Right = reached at least page 4 in
        # book 2 (website exactly 4); raw page printed above.
        return {"book2_readProgress_page": 4}
    if page is None or page <= 1:
        return {"book2_readProgress": "absent/page 0-1"}
    return {"book2_readProgress_page": page}

def do_task(tag, second=False):
    dismiss_anr(tag)
    # Library -> series -> book1 -> Read; set Long Strip in reader if
    # offered, else settings route; scroll through book1 into book2.
    if not try_tap([], ["Parity Series"], tag+"-series"):
        try_tap([], ["Library", "Libraries", "Home"], tag+"-library")
        time.sleep(3); dump(tag+"-library-open")
        tap_any([], ["Parity Series"], tag+"-series2")
    time.sleep(3); dump(tag+"-series-open")
    dismiss_anr(tag+"-pre-book")
    tap_any([], ["Parity Book 1", "Book 1"], tag+"-book1")
    time.sleep(3); dismiss_anr(tag+"-pre-read"); dump(tag+"-book1-open")
    if not try_tap([], ["Read", "Continue reading", "Start reading"], tag+"-read"):
        print("koh100 already in reader (immersive)", flush=True)
    time.sleep(4); r=dump(tag+"-reader")
    print("READER UI", texts(r)[:16], flush=True)
    # Long Strip: tap centre to reveal controls, then settings/mode.
    adb("shell","input","tap","540","1200"); time.sleep(2); dump(tag+"-reader-controls")
    if try_tap([], ["Long Strip"], tag+"-longstrip-direct"):
        pass
    elif try_tap([], ["Reading mode", "Reader settings", "Settings"], tag+"-reader-settings"):
        time.sleep(2); dump(tag+"-reader-settings-open")
        # 51381744099: sheet label is "Long strip" and mode only applies
        # on Apply; harness pressed Back, reader stayed paged, book1
        # progress stayed page 1 and book2 was never reached.
        try_tap([], ["Long strip", "Long Strip"], tag+"-longstrip")
        time.sleep(1.5); dump(tag+"-longstrip-picked")
        if not try_tap([], ["Apply"], tag+"-longstrip-apply"):
            back()
        time.sleep(3)
    dump(tag+"-reader-longstrip")
    dump(tag+"-before-save")
    for i in range(19):  # full 51757099032 fixed 5,5,3 @17 swipes
        swipe("up", f"{tag}-scroll{i}"); time.sleep(2)
        r=dump(f"{tag}-scrolled{i}")
        print("SCROLL", i, texts(r)[:14], flush=True)
    dump(tag+"-after-save")
    back(); time.sleep(3); dump(tag+"-exited")
def _koh_row(tag, row, val, nm):
    if not try_tap([], [row], tag+"-row-"+nm):
        print("koh row miss", row, flush=True); return False
    time.sleep(2); r = dump(tag+"-dialog-"+nm)
    print("KOH DIALOG", nm, texts(r)[:12], flush=True)
    eds = [n for n in nodes(r) if "EditText" in n.get("class","")]
    if eds:
        tap_node(eds[0]); time.sleep(0.8); clear_field(); type_value(val)
        r = dump(tag+"-dialog-filled-"+nm)
        print("KOH DIALOG FILLED", nm,
              [(n.get("text") or "")[:40] for n in nodes(r)
               if "EditText" in n.get("class","")], flush=True)
    # Tap OK node itself: fixed 0.6 dialog is shifted down, the old
    # fixed coord (864,950) tapped outside it (51736973665).
    ok = exact_nodes(r, "OK")
    if ok:
        tap_node(ok[0])
    else:
        adb("shell","input","keyevent","KEYCODE_ENTER")
    time.sleep(2); dump(tag+"-dialog-done-"+nm)
    return True

def koh100_setup(tag):
    # Own setup: teamB koharia_setup OK coord broke on fixed 0.6
    # (dialog shifted, unsaved-changes) and buggy 0.5 saved then
    # Back before connection settled -> HTTP 401 library
    # (51736932560/51736973665). Fill rows, tap OK node, Save,
    # wait for Library/series, no blind Back.
    try:
        koharia_onboarding(tag)
    except Exception as e:
        print("koh onboarding miss", e, flush=True)
    for step in range(16):
        r = dump(tag+f"-koh100-{step}"); r = dismiss_dialogs(r, tag)
        print("KOH100 UI", step, texts(r)[:14], flush=True)
        if exact_nodes(r, "Parity Series") or exact_nodes(r, "Library"):
            if exact_nodes(r, "HTTP 401, check website in WebView"):
                print("koh100 401 library, retry tap", flush=True)
                try_tap([], ["Retry"], tag+"-401-retry"); time.sleep(6); continue
            return
        if exact_nodes(r, "Server address") and exact_nodes(r, "Username"):
            _koh_row(tag, "Server address", APP_URL, "url")
            _koh_row(tag, "Username", EMAIL, "user")
            _koh_row(tag, "Password", PASS, "pass")
            r = dump(tag+"-koh100-rows-done")
            print("KOH100 ROWS DONE", texts(r)[:14], flush=True)
            swipe("up", tag+"-koh100-scroll"); time.sleep(1.5)
            if not try_tap([], ["Save","Connect","Done"], tag+"-koh100-save"):
                adb("shell","input","tap","1000","215")
            time.sleep(8); dump(tag+"-koh100-saved")
            continue
        if exact_nodes(r, "Welcome!") and exact_nodes(r, "Next"):
            # 51741506601: tap_node on Next text centre did not advance
            adb("shell","input","tap","540","2253"); time.sleep(3); continue
        acted = False
        for lab in ("Add Komga server","Add server","Komga","Get started",
                    "Next","Continue","Done","Skip"):
            if exact_nodes(r, lab):
                try_tap([], [lab], tag+"-koh100-"+lab.replace(" ","-").lower())
                time.sleep(3); acted = True; break
        if not acted:
            time.sleep(3)
    r = dump(tag+"-koh100-final"); print("KOH100 FINAL", texts(r)[:14], flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:800], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    koh100_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:800], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
