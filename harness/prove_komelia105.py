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
from teamB_common import dismiss_anr, dismiss_update, tap_exact

PORT, PKG = 12603, "io.github.snd_r.komelia"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
SERIES = "Parity Series 105"

def client(auth=True):
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403))
    if auth:
        c.headers["Authorization"] = "Basic " + base64.b64encode(
            f"{USER}@example.com:{PASS}".encode()).decode()
    return c

def _png(rgb):
    import zlib, struct
    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(rgb) * 8 for _ in range(8))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
COLORS = {"red": (255,0,0), "green": (0,200,0), "blue": (0,0,255),
          "yellow": (255,255,0), "magenta": (255,0,255)}
def make_cbz(path, pages, colors=("red","green","blue","yellow","magenta")):
    with zipfile.ZipFile(path, "w") as z:
        for i in range(1, pages + 1):
            z.writestr(f"{i:03d}.png", _png(COLORS[colors[(i-1)%len(colors)]]))

def seed():
    c = client(auth=False)
    # Komga claim: headers, no body (koharia-72/100 verified shape).
    code, d = c.req("POST", "/api/v1/claim", None,
                    {"X-Komga-Email": f"{USER}@example.com",
                     "X-Komga-Password": PASS})
    print("komga claim", code, str(d)[:200], flush=True)
    here = os.path.dirname(os.path.abspath(__file__))
    media = os.path.join(here, "..", "cases", "komelia-105", "docker", "media")
    d = os.path.join(media, SERIES); os.makedirs(d, exist_ok=True)
    make_cbz(os.path.join(d, "Parity Book 1.cbz"), 2)
    make_cbz(os.path.join(d, "Parity Book 2.cbz"), 3, ("blue","yellow","magenta"))
    print("cbz fixture written", d, flush=True)
    c = client()
    code, libs = c.json("GET", "/api/v1/libraries")
    print("libraries", code, str(libs)[:400], flush=True)
    lib_id = next((l.get("id") for l in libs if isinstance(l, dict)
                   and l.get("name") == "Parity"), None) if isinstance(libs, list) else None
    if not lib_id:
        code, lib = c.json("POST", "/api/v1/libraries",
                           {"name": "Parity", "root": "/media",
                            "scanInterval": "DISABLED", "hashFiles": True})
        print("library create", code, str(lib)[:400], flush=True)
        lib_id = lib.get("id") if isinstance(lib, dict) else None
    for _ in range(40):
        if lib_id:
            print("scan", c.req("POST", f"/api/v1/libraries/{lib_id}/scan")[0], flush=True)
        if book2(c): break
        time.sleep(5)
    if not book2(c):
        raise RuntimeError("SEED GATE: Parity Book 2 not in Komga after scan")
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
    if not b2: return {"book2_read_progress": "book2 absent"}
    code, out = c.json("GET", f"/api/v1/books/{b2['id']}")
    rp = out.get("readProgress") if isinstance(out, dict) else None
    print("book2 readProgress", rp, flush=True)
    if not rp:
        return {"book2_read_progress": None}
    page = rp.get("page")
    if page == 1:
        return {"book2_read_progress": {"page": 1, "status": "IN_PROGRESS"}}
    return {"book2_read_progress": {"page": page, "status": rp.get("status") or ("COMPLETED" if rp.get("completed") else "IN_PROGRESS")}}

def dismiss_gotit(tag):
    # Immersive "Viewing full screen / Got it" overlay (51392249255:
    # home-card branch never dismissed it, swipes hit overlay, fixed
    # also null). Tap Got it coords, dump to verify overlay gone.
    for i in range(3):
        r=dump(tag+f"-gotit{i}")
        if not find(r, substr="Got it") and not find(r, substr="Viewing full screen"):
            print("gotit gone",i,flush=True); return
        adb("shell","input","tap","860","660"); time.sleep(2)
    dump(tag+"-gotit-done")

def reader_advance(tag, label):
    # 51740265492: right-edge tap + swipe-left did not advance (page 1).
    # Try tap zones / swipe directions / keys until UI page/book changes.
    attempts = [
        ("tap-left", ["shell","input","tap","130","1200"]),
        ("swipe-right", ["shell","input","swipe","200","1200","900","1200","300"]),
        ("vol-up", ["shell","input","keyevent","KEYCODE_VOLUME_UP"]),
        ("vol-down", ["shell","input","keyevent","KEYCODE_VOLUME_DOWN"]),
        ("dpad-right", ["shell","input","keyevent","KEYCODE_DPAD_RIGHT"]),
        ("page-down", ["shell","input","keyevent","KEYCODE_PAGE_DOWN"]),
        ("tap-right-low", ["shell","input","tap","950","1800"]),
        ("tap-left-low", ["shell","input","tap","130","1800"]),
    ]
    for name, cmd in attempts:
        adb(*cmd); time.sleep(2)
        adb("shell","input","tap","540","1200"); time.sleep(2)
        r=dump(tag+f"-{label}-{name}")
        tx=[x[0] for x in texts(r) if x[0]]
        print("ADVANCE TRY",label,name,tx[:10],flush=True)
        if "2" in tx or any("Book 2" in (x or "") for x in tx):
            print("ADVANCED",label,name,flush=True); break
    print("MID PROGRESS",label,get(),flush=True)

def do_task(tag, second=False):
    r = dump(tag + "-home-probe")
    print("KOMELIA HOME", texts(r)[:20], flush=True)
    if exact_nodes(r, "Parity Book 1"):
        tap_any([], ["Parity Book 1"], tag + "-book1-card"); time.sleep(2)
        dump(tag + "-book1-detail")
        tap_any([], ["Read", "Continue reading", "Start reading"],
                tag + "-read"); time.sleep(3); dump(tag + "-reader-p1")
        dismiss_gotit(tag)
        reader_advance(tag, "next-p2"); dismiss_gotit(tag+"-p2")
        reader_advance(tag, "next-book2p1"); dismiss_gotit(tag+"-b2")
        dump(tag + "-reader-book2")
        if second:
            adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
        else:
            if not try_tap([], ["Close", "Exit", "Back"], tag + "-exit-reader"):
                adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(2)
        time.sleep(3); dump(tag + "-after-save"); return
    if try_tap([], ["Libraries"], tag + "-libraries-tab"):
        time.sleep(2); r = dump(tag + "-libraries-open")
        print("KOMELIA LIBRARIES", texts(r)[:20], flush=True)
        try_tap([], ["Parity"], tag + "-library-parity"); time.sleep(2)
        r = dump(tag + "-library-open")
        print("KOMELIA LIBRARY", texts(r)[:20], flush=True)
    if not exact_nodes(dump(tag + "-series-probe"), SERIES):
        tap_any([], ["Library", "Libraries", "Parity"], tag + "-library")
        time.sleep(2); dump(tag + "-libraries")
    tap_any([], [SERIES, "Parity Series"], tag + "-series"); time.sleep(2)
    r = dump(tag + "-series-detail")
    if exact_nodes(r, "Parity Book 2") and not exact_nodes(r, "Parity Book 1"):
        # On-deck card opened Book 2 detail directly (51310863418).
        back(); time.sleep(2); dump(tag + "-back-home")
        # Series title in header / library tab route
        if not try_tap([], [SERIES], tag + "-series2"):
            try_tap([], ["Libraries", "Library"], tag + "-libraries2")
            time.sleep(2); dump(tag + "-libraries2-open")
            try_tap([], ["Parity"], tag + "-library-parity"); time.sleep(2)
            dump(tag + "-library-open")
            try_tap([], [SERIES, "Parity Series"], tag + "-series3")
            time.sleep(2); dump(tag + "-series3-open")
    tap_any([], ["Parity Book 1", "Book 1"], tag + "-book1"); time.sleep(2)
    dump(tag + "-book1-detail")
    tap_any([], ["Read", "Continue reading", "Start reading"], tag + "-read")
    time.sleep(3); dump(tag + "-reader-p1")
    # Immersive "Got it" overlay blocks page turns (51381712651:
    # fixed also null). Dismiss before swiping.
    dismiss_gotit(tag); dump(tag + "-before-save")
    reader_advance(tag, "next-p2")       # book1 page 2
    dismiss_gotit(tag+"-p2")
    reader_advance(tag, "next-book2p1")  # switches book2 p1 (bug)
    dismiss_gotit(tag+"-b2")
    dump(tag + "-reader-book2")
    if second:  # alt: exit via back twice instead of reader close control
        adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(2)
    else:
        if not try_tap([], ["Close", "Exit", "Back"], tag + "-exit-reader"):
            adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(2)
    time.sleep(3); dump(tag + "-after-save")
    try_tap([], ["Home"], tag + "-home"); time.sleep(3); dump(tag + "-home-done")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG); launch(pkg, tag)
    dismiss_anr(tag); dismiss_update(tag)
    try:
        setup_server_login(tag, APP_URL, user=f"{USER}@example.com")
    except RuntimeError:
        dismiss_anr(tag + "-retry"); time.sleep(3)
        dismiss_update(tag + "-retry")
        setup_server_login(tag + "-retry", APP_URL, user=f"{USER}@example.com")
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
