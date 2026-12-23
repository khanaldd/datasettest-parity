#!/usr/bin/env python3
"""komelia-105 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 7 actions.
Bug: reading book1 p1->p2->next switches to book2 p1, exit reader: book2 not
in Keep Reading (readProgress absent/page0). Right: page1 IN_PROGRESS.
Seed: Komga claim/admin made-up user, library scan of seeded CBZ series
(book1 2pp, book2 >=2pp) - fixture must be in komga-media volume (gate:
MEDIA_DIR env path on runner, generated CBZs written by seed if set).
Check: GET /api/v1/books/{book2} readProgress (basic auth, in memory)."""
import os, sys, time, base64, zipfile, io
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, PKG = 12603, "io.github.snd_r.komelia"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
SERIES = "Parity Series 105"

def client(auth=True):
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403))
    if auth:
        c.headers["Authorization"] = "Basic " + base64.b64encode(
            f"{USER}@example.com:{PASS}".encode()).decode()
    return c

def make_cbz(path, pages):
    # 1x1 PNG pages; Komga counts images in archive
    png = bytes.fromhex("89504e470d0a1a0a0000000d494844520000000100000001"
                        "08060000001f15c4890000000a49444154789c630001000005"
                        "00010d0a2db40000000049454e44ae426082")
    with zipfile.ZipFile(path, "w") as z:
        for i in range(1, pages + 1):
            z.writestr(f"{i:03d}.png", png)

def seed():
    c = client(auth=False)
    # first-run claim (Komga: POST /api/v1/claim with email/password) - gate
    for path, body in [("/api/v1/claim", {"email": f"{USER}@example.com",
                                          "password": PASS}),
                       ("/api/v1/users", {"email": f"{USER}@example.com",
                                          "password": PASS, "roles": ["ADMIN"]})]:
        print("claim/user", path, c.json("POST", path, body)[0], flush=True)
    media = os.environ.get("MEDIA_DIR", "")
    if media:
        d = os.path.join(media, SERIES); os.makedirs(d, exist_ok=True)
        make_cbz(os.path.join(d, "Parity Book 1.cbz"), 2)
        make_cbz(os.path.join(d, "Parity Book 2.cbz"), 3)
        print("cbz fixture written", d, flush=True)
    else:
        print("MEDIA GATE: MEDIA_DIR unset; CBZ fixture must pre-exist in volume",
              flush=True)
    c = client()
    code, libs = c.json("GET", "/api/v1/libraries")
    print("libraries", code, libs, flush=True)
    if isinstance(libs, list) and not libs:
        code, lib = c.json("POST", "/api/v1/libraries",
                           {"name": "Parity", "root": "/media"})
        print("library create", code, lib, flush=True); libs = [lib]
    for lib in libs if isinstance(libs, list) else []:
        if isinstance(lib, dict) and lib.get("id"):
            print("scan", c.req("POST", f"/api/v1/libraries/{lib['id']}/scan")[0],
                  flush=True)
    for _ in range(30):
        if book2(c): break
        time.sleep(4)
    b2 = book2(c)
    if not b2:
        raise RuntimeError("SEED GATE: Parity Book 2 not in Komga after scan")
    # reset read progress on both books
    for b in books(c):
        print("reset progress", b.get("name"),
              c.req("DELETE", f"/api/v1/books/{b['id']}/read-progress")[0], flush=True)
    return get()

def books(c):
    code, out = c.json("GET", "/api/v1/books?size=100")
    content = out.get("content", []) if isinstance(out, dict) else []
    return [b for b in content if "Parity Book" in (b.get("name") or "")]

def book2(c):
    return next((b for b in books(c) if "Book 2" in (b.get("name") or "")), None)

def get():
    c = client(); b2 = book2(c)
    if not b2: return {"book2_read_progress": None, "error": "book2 absent"}
    code, out = c.json("GET", f"/api/v1/books/{b2['id']}")
    rp = out.get("readProgress") if isinstance(out, dict) else None
    print("book2 readProgress", rp, flush=True)
    return {"book2_read_progress": rp}

def do_task(tag, second=False):
    tap_any([], ["Library", "Libraries", "Parity"], tag + "-library")
    time.sleep(2); dump(tag + "-libraries")
    tap_any([], [SERIES, "Parity Series"], tag + "-series"); time.sleep(2)
    dump(tag + "-series-detail")
    tap_any([], ["Parity Book 1", "Book 1"], tag + "-book1"); time.sleep(2)
    dump(tag + "-book1-detail")
    tap_any([], ["Read", "Continue reading", "Start reading"], tag + "-read")
    time.sleep(3); dump(tag + "-reader-p1")
    dump(tag + "-before-save")
    swipe("left", tag + "-next-p2"); time.sleep(2)       # book1 page 2
    swipe("left", tag + "-next-book2p1"); time.sleep(3)  # switches book2 p1 (bug)
    dump(tag + "-reader-book2")
    if second:  # alt: exit via back twice instead of reader close control
        adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
    else:
        try_tap([], ["Close", "Exit", "Back"], tag + "-exit-reader")
    time.sleep(3); dump(tag + "-after-save")
    try_tap([], ["Home"], tag + "-home"); time.sleep(3); dump(tag + "-home-done")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    setup_server_login(tag, APP_URL, user=f"{USER}@example.com")
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
