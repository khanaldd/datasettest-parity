#!/usr/bin/env python3
"""lagrange-288 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier A, 12-14 actions.
Bug: multipart audiobook progress capped at track-1 share, audioAssetId stays
track 1. Right: progress >50%, asset track 4 after listening track3->4.
GATES (pack): BookOrbit API route TBD, multipart grouping, sync timing.
Seed: generate 4 equal silent MP3 tracks into case docker/books/Parity Test
Book/, setup/login API discovery (bootstrap token), library scan attempts,
progress discovery over candidate endpoints (raw JSON printed). If no
progress field found, get() returns bucket 'unknown' -> verdict NOT_PROVEN,
never UI-only proof."""
import os, sys, time, re, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import dismiss_anr, dismiss_update, tap_exact, flat

PORT, PKG = 12306, "com.vangeaux.lagrange"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
EMAIL = "parity@example.invalid"
LPASS = "Parity-madeup-pass-123"
BOOT = os.environ.get("SETUP_BOOTSTRAP_TOKEN", "parity-madeup-bootstrap-123")
_c = None
_baseline_session = 0

def fixture():
    here = os.path.dirname(os.path.abspath(__file__))
    book = os.path.join(here, "..", "cases", "lagrange-288", "docker",
                        "books", "Parity Author", "Parity Test Book")
    os.makedirs(book, exist_ok=True)
    for i in range(1, 5):
        path = os.path.join(book, f"track0{i}.mp3")
        if os.path.exists(path) and os.path.getsize(path) > 10000:
            continue
        # 60s silent MP3 via ffmpeg if present, else minimal repeated frames
        r = subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
                            "-i", "anullsrc=r=44100:cl=mono", "-t", "60",
                            "-metadata", f"title=Track {i}",
                            "-metadata", "album=Parity Test Book", path],
                           capture_output=True, text=True)
        print("ffmpeg track", i, r.returncode, r.stderr[-300:], flush=True)
        if r.returncode != 0:
            frame = bytes.fromhex("fffb9064") + b"\x00" * 413  # silent-ish frame
            open(path, "wb").write(frame * 3000)
    print("fixture", book, os.listdir(book), flush=True)

def client():
    global _c
    if _c:
        return _c
    fixture()
    c = Client(BASE); wait_health(c, "/", timeout=600, want=(200,302,401,403,404))
    # setup/login discovery: print every shape (explore-lock)
    base = {"username": USER, "name": "Parity", "email": EMAIL,
            "password": LPASS}
    for extra, hdrs in [({"setupToken": BOOT}, None),
                        ({}, {"X-Setup-Token": BOOT}),
                        ({"bootstrap_token": BOOT}, None), ({}, None)]:
        body = dict(base); body.update(extra)
        code, d = c.json("POST", "/api/v1/auth/setup", body, hdrs) \
            if hdrs else c.json("POST", "/api/v1/auth/setup", body)
        print("setup attempt", sorted(extra), bool(hdrs), code, flush=True)
        if code in (200, 201):
            break
    tok = None
    for path, body in [("/api/v1/auth/login", {"username": USER,
                                               "password": LPASS})]:
        code, d = c.json("POST", path, body)
        if isinstance(d, dict):
            tok = d.get("accessToken") or d.get("token") or \
                (d.get("data") or {}).get("accessToken")
        if tok:
            break
    if tok:
        c.headers["Authorization"] = "Bearer " + tok
        print("bookorbit token obtained (not printed)", flush=True)
    else:
        print("WARNING no token; API discovery continues unauthenticated "
              "(explore gate)", flush=True)
    _c = c
    return c

def discover(c):
    """Candidate library/book/progress endpoints; return merged JSON text."""
    texts = []
    for path in ["/api/v1/libraries", "/api/v1/books/1",
                 "/api/v1/books/1/sessions", "/api/v1/libraries/1/books",
                 "/api/v1/books/1/progress",
                 "/api/v1/users/me/progress", "/api/v1/me/books/1",
                 "/api/v1/books", "/api/v1/audiobooks",
                 "/api/libraries", "/api/books", "/api/audiobooks",
                 "/api/library/books", "/api/users/me/progress",
                 "/api/progress", "/api/me/progress", "/api/docs",
                 "/api/v1/users/me", "/api/v1/health"]:
        code, txt = c.req("GET", path)
        if code == 200:
            texts.append((path, txt))
    # create library over /books if none, then scan variants
    code, libs = c.json("GET", "/api/v1/libraries")
    print("libraries v1", code, str(libs)[:600], flush=True)
    rows = libs if isinstance(libs, list) else (libs.get("data") or libs.get("items") or []) if isinstance(libs, dict) else []
    if not rows:
        for body in [{"name": "Parity Library", "type": "books",
                      "icon": "book", "folders": ["/books"]}]:
            code, out = c.json("POST", "/api/v1/libraries", body)
            print("create library", code, str(out)[:600], flush=True)
            if code in (200, 201): break
    code, libs = c.json("GET", "/api/v1/libraries")
    rows = libs if isinstance(libs, list) else (libs.get("data") or []) if isinstance(libs, dict) else []
    for row in rows:
        lid = row.get("id")
        for path in [f"/api/v1/libraries/{lid}/scan",
                     f"/api/v1/libraries/{lid}/rescan",
                     f"/api/v1/libraries/{lid}/refresh"]:
            print("scan try", path, c.json("POST", path, {})[0], flush=True)
    import time as _t; _t.sleep(8)
    code, libs = c.json("GET", "/api/v1/libraries")
    print("libraries after scan", code, str(libs)[:800], flush=True)
    return texts

def relogin():
    """Access token expires ~15 min (51435866639: buggy-3 readback
    401, fixed arms then failed). Re-login before every seed/get."""
    c = client()
    code, d = c.json("POST", "/api/v1/auth/login",
                     {"username": USER, "password": LPASS})
    tok = d.get("accessToken") if isinstance(d, dict) else None
    if tok:
        c.headers["Authorization"] = "Bearer " + tok
        print("relogin ok", code, flush=True)
    else:
        print("relogin FAILED", code, flush=True)
    return c

def seed():
    global _baseline_session
    c = relogin()
    # Reset attempts (best-effort, printed). 51450807832: real progress
    # lives in /sessions (endProgress + bookFileId); per-file
    # /progress percentage stayed 0 even at 99.6% session progress.
    for method, path, body in [
            ("DELETE", "/api/v1/books/1/sessions", None),
            ("DELETE", "/api/v1/books/1/progress", None),
            ("POST", "/api/v1/books/1/progress/reset", {}),
            ("POST", "/api/v1/books/1/read-status", {"status": "unread"}),
            ("PUT", "/api/v1/books/1/read-status", {"status": "unread"}),
            ("DELETE", "/api/v1/books/1/read-status", None)]:
        print("progress reset try", method, path,
              c.json(method, path, body)[0], flush=True)
    time.sleep(2)
    found = discover(c)
    print("discover endpoints ok", [p for p, _ in found], flush=True)
    # Baseline: only sessions created after this seed count for the
    # arm, so stale progress from prior arms cannot contaminate.
    code, d = c.json("GET", "/api/v1/books/1/sessions?pageSize=100")
    items = d.get("items") or [] if isinstance(d, dict) else []
    _baseline_session = max([i.get("id") or 0 for i in items], default=0)
    print("lagrange baseline session", _baseline_session,
          "existing", len(items), flush=True)
    return get()

def get():
    c = relogin()
    code, d = c.json("GET", "/api/v1/books/1/sessions?pageSize=100")
    items = d.get("items") or [] if isinstance(d, dict) else []
    fresh = [i for i in items if (i.get("id") or 0) > _baseline_session]
    print("lagrange sessions", code, "total", len(items),
          "fresh", [(i.get("id"), i.get("bookFileId"),
                     i.get("endProgress")) for i in fresh], flush=True)
    for path in ("/api/v1/books/1/audio-progress",
                 "/api/v1/books/1/playback-progress",
                 "/api/v1/books/1/audiobook-progress",
                 "/api/v1/books/1/editions",
                 "/api/v1/books/1/manifest"):
        code3, d3 = c.json("GET", path)
        print("lagrange audio discover", path, code3, str(d3)[:800], flush=True)
    if fresh:
        latest = max(fresh, key=lambda i: i.get("id") or 0)
        pct = float(latest.get("endProgress") or 0)
        bucket = "<=30" if pct <= 30 else ">50" if pct > 50 else "30-50"
        return {"progress_bucket": bucket,
                "asset_track": latest.get("bookFileId")}
    return {"progress_bucket": "unknown", "asset_track": None}

def do_task(tag, second=False):
    tap_any([], ["Library", "Books", "Audiobooks"], tag + "-library")
    time.sleep(3); r = dump(tag + "-library-open"); print("LIBRARY", texts(r), flush=True)
    tap_any([], ["Parity Test Book"], tag + "-book")
    time.sleep(3); dump(tag + "-book-open")
    tap_any(["play"], ["Play"], tag + "-play")
    time.sleep(3); dump(tag + "-playing")
    if not second:
        # 51452930866: chapter-jump route gave RIGHT on buggy
        # (sessions file4/100%). Report route is natural playback
        # past track 1: seek +30 then let each 60s track cross its
        # boundary in real time into tracks 2, 3, 4.
        for i in range(3):
            try_tap(["forward", "seek"],
                    ["Skip forward 30 seconds", "+30", "Forward"],
                    tag + f"-nat-seek{i}")
            time.sleep(38); dump(tag + f"-nat-cross{i}")
        try_tap(["forward", "seek"],
                ["Skip forward 30 seconds", "+30", "Forward"],
                tag + "-nat-seek-final")
        time.sleep(3); dump(tag + "-before-save")
        tap_any(["pause"], ["Pause", "Pause audiobook"], tag + "-pause")
        time.sleep(6); dump(tag + "-after-save")
        back(); time.sleep(2); dump(tag + "-book-after")
        return
    for track in ["3", "4"]:
        if not try_tap([], ["Tracks", "Chapters", "Track list", "Contents",
                            "Select audiobook chapter"],
                       tag + f"-tracks-{track}"):
            r = dump(tag + "-chapter-probe")
            hit = [n for n in nodes(r) if (n.get("content-desc") or "")
                   == "Select audiobook chapter"]
            if hit: tap_node(hit[0]); time.sleep(2)
        time.sleep(2); r = dump(tag + f"-track-list-{track}")
        print("TRACKS", texts(r), flush=True)
        tap_any([], [f"Track {track}", f"track0{track}", track], tag + f"-track{track}")
        time.sleep(2); dump(tag + f"-track{track}-open")
        try_tap(["play"], ["Play"], tag + f"-play{track}")
        time.sleep(3)
        for i in range(2 if track == "3" else 1):
            if not try_tap(["forward", "seek"], ["+30", "30s", "Forward",
                                                 "Seek forward",
                                                 "Skip forward 30 seconds"],
                           tag + f"-seek{track}-{i}"):
                print("seek control miss (explore)", flush=True)
            time.sleep(2); dump(tag + f"-seeked{track}-{i}")
    dump(tag + "-before-save")  # before pause (progress sync point)
    tap_any(["pause"], ["Pause", "Pause audiobook"], tag + "-pause")
    time.sleep(6); dump(tag + "-after-save")  # sync wait
    back(); time.sleep(2); dump(tag + "-book-after")

def lagrange_setup(tag):
    dismiss_anr(tag); dismiss_update(tag)
    r = dump(tag + "-lag-setup0"); print("LAG SETUP0", texts(r)[:14], flush=True)
    # Server URL is a desc-labelled field; generic setup filled name w/ pass.
    # fixed 2.1.0: desc 'server server URL' + 'Select server type'
    # (51435866639 fixed-1 stranded on setup). Choose BookOrbit type
    # first if a selector is present.
    if exact_nodes(r, "Select server type") or exact_nodes(r, "Server type"):
        try_tap([], ["Select server type", "Server type"], tag + "-lag-type")
        time.sleep(2); r = dump(tag + "-lag-type-open")
        print("LAG TYPE", texts(r)[:16], flush=True)
        try_tap([], ["BookOrbit"], tag + "-lag-type-bookorbit")
        time.sleep(2); r = dump(tag + "-lag-after-type")
        print("LAG AFTER TYPE", texts(r)[:16], flush=True)
    hit = [n for n in nodes(r)
           if "server url" in (n.get("content-desc") or "").lower()]
    if hit:
        tap_node(hit[0]); time.sleep(1.5)
        adb("shell", "input", "text", APP_URL)
        time.sleep(1); hide_kb(); dump(tag + "-lag-url-filled")
        tap_exact(["Continue", "Connect", "Next"], tag + "-lag-continue")
        time.sleep(5)
    r = dump(tag + "-lag-login"); print("LAG LOGIN", texts(r)[:16], flush=True)
    if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
        setup_server_login(tag, APP_URL, user=USER, password=LPASS)
    r = dump(tag + "-lag-ready"); print("LAG READY", texts(r)[:16], flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    lagrange_setup(tag)
    do_task(tag, second=second); time.sleep(5)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
