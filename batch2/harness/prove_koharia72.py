#!/usr/bin/env python3
"""koharia-72 prove harness (LOCAL PREP ONLY, not run).
Bug: Koharia 0.3.0 mark-as-unread does not clear Komga readProgress
(completed=true, page=6 stays). Fixed 0.4.1 + Komga web: progress cleared
(normalized completed=false, page=0).
Seed: Komga first admin (claim/user-create variants printed), library over
./media bind mount with generated 6-page CBZ, scan, mark book completed via
PATCH read-progress before each arm. Made-up account only."""
import os, sys, json, time, zipfile, struct, zlib, base64
import urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT, PKG = 12204, "app.koharia"
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
EMAIL = "parity@example.invalid"
_auth = base64.b64encode(f"{EMAIL}:{PASS}".encode()).decode()
_book_id = None

def req(method, path, body=None, auth=True):
    r = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json",
                 **({"Authorization": "Basic " + _auth} if auth else {})})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "ignore")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw[:500]

def ensure_admin():
    for i in range(30):
        code, d = req("GET", "/api/v1/users/me")
        print("komga me", code, str(d)[:300], flush=True)
        if code == 200:
            return
        # First-run claim variants (Komga: POST /api/v1/users when empty,
        # or /api/v1/claim in newer builds); printed for explore lock.
        for path, body in [
            ("/api/v1/users", {"email": EMAIL, "password": PASS,
                               "roles": ["ADMIN", "USER", "FILE_DOWNLOAD", "PAGE_STREAMING"]}),
            ("/api/v1/claim", {"email": EMAIL, "password": PASS}),
        ]:
            code, d = req("POST", path, body, auth=False)
            print("claim try", path, code, str(d)[:300], flush=True)
            if code in (200, 201, 204):
                break
        time.sleep(2)
    raise RuntimeError("komga admin seed failed (see claim tries)")

def _png(w=200, h=300, rgb=(180, 60, 60)):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

def generate_cbz():
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", "koharia-72", "docker", "media",
                     "Parity Series")
    os.makedirs(d, exist_ok=True)
    cbz = os.path.join(d, "Parity Book 1.cbz")
    if not (os.path.exists(cbz) and os.path.getsize(cbz) > 1000):
        with zipfile.ZipFile(cbz, "w") as z:
            for i in range(1, 7):
                z.writestr(f"{i:03d}.png", _png(rgb=(40 + i * 30, 80, 160)))
        print("generated cbz", cbz, os.path.getsize(cbz), flush=True)

def ensure_library_and_book(timeout=180):
    global _book_id
    generate_cbz()
    code, libs = req("GET", "/api/v1/libraries")
    print("libraries", code, str(libs)[:600], flush=True)
    lib_id = None
    if isinstance(libs, list):
        for l in libs:
            if l.get("name") == "Parity Library":
                lib_id = l.get("id")
    if not lib_id:
        code, d = req("POST", "/api/v1/libraries",
                      {"name": "Parity Library", "root": "/media",
                       "scanInterval": "DISABLED", "hashFiles": True})
        print("create library", code, str(d)[:600], flush=True)
        lib_id = d.get("id") if isinstance(d, dict) else None
    if lib_id:
        print("scan library", req("POST", f"/api/v1/libraries/{lib_id}/scan"), flush=True)
    t0 = time.time()
    while time.time() - t0 < timeout:
        code, d = req("GET", "/api/v1/books?search=" +
                      urllib.parse.quote("Parity Book") + "&size=20")
        rows = d.get("content") if isinstance(d, dict) else None
        print("books search", code, [(b.get("id"), b.get("name")) for b in (rows or [])],
              flush=True)
        if rows:
            _book_id = rows[0].get("id")
            return _book_id
        if lib_id:
            req("POST", f"/api/v1/libraries/{lib_id}/scan")
        time.sleep(5)
    raise RuntimeError("komga book not indexed (see scan/search dumps)")

def get():
    code, d = req("GET", f"/api/v1/books/{_book_id}")
    prog = d.get("readProgress") if isinstance(d, dict) else None
    print("book readProgress", code, prog, flush=True)
    if not prog:
        return {"completed": False, "page": 0}
    return {"completed": bool(prog.get("completed")), "page": int(prog.get("page") or 0)}

def seed():
    ensure_admin()
    ensure_library_and_book()
    # Reset then mark completed (page 6 of 6) as the pre-task state.
    print("delete progress", req("DELETE", f"/api/v1/books/{_book_id}/read-progress"), flush=True)
    code, d = req("PATCH", f"/api/v1/books/{_book_id}/read-progress",
                  {"page": 6, "completed": True})
    print("mark completed", code, str(d)[:400], flush=True)
    g = get()
    if g != {"completed": True, "page": 6}:
        print("WARNING seed progress != completed/6 (page semantics explore lock):", g,
              flush=True)
    return g

def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    if try_tap([], ["Add server", "Add", "Login", "Sign in"], tag + "-add"):
        time.sleep(2)
    set_field(["server", "url", "host", "address"], ["Server", "URL", "Host", "Address"],
              APP_URL, tag + "-server")
    set_field(["username", "email", "user"], ["Username", "Email", "User"], EMAIL, tag + "-user")
    set_field(["password"], ["Password"], PASS, tag + "-pass")
    back()
    tap_any(["login", "connect", "save"], ["Log in", "Login", "Connect", "Save", "Sign in"],
            tag + "-login")
    time.sleep(6)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)

def do_task(tag, second=False):
    tap_any([], ["Parity Series", "Parity Library", "Library"], tag + "-series")
    time.sleep(2); dump(tag + "-series-page")
    if second:
        # Alt route: open book detail, menu mark unread.
        tap_any([], ["Parity Book 1", "Parity Book"], tag + "-book")
        time.sleep(2); dump(tag + "-book-page")
        if not try_tap([], ["Mark as unread", "Mark unread"], tag + "-unread-direct"):
            tap_any([], ["More options"], tag + "-overflow")
            time.sleep(1.2); dump(tag + "-book-menu")
            tap_any([], ["Mark as unread", "Mark unread"], tag + "-unread")
    else:
        long_press_text("Parity Book", tag + "-longpress")
        tap_any([], ["Mark as unread", "Mark unread"], tag + "-unread")
    time.sleep(1.5); dump(tag + "-after-unread")
    try_tap([], ["OK", "Confirm", "Yes"], tag + "-confirm")
    time.sleep(3); dump(tag + "-final")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
