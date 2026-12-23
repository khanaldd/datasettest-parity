#!/usr/bin/env python3
"""lissen-337 prove harness (LOCAL PREP ONLY, not run).
Bug: Lissen 1.9.4 finishing last chapter wraps to first and syncs
currentTime~=0, isFinished=false. Fixed 1.9.5 + ABS web: finished=true.
Normalized check {"finished": bool, "at_start": currentTime<5s} avoids
exact-duration equality. Seed: ABS root init (made-up), library over
./audiobooks bind mount, 12 short fixture tracks (ffmpeg MP3 / WAV
fallback), scan, progress reset before each arm."""
import os, sys, json, time, subprocess, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT, PKG = 12205, "org.grakovne.lissen"
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
_token = None
_item_id = None

def req(method, path, body=None, auth=True):
    r = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json",
                 **({"Authorization": "Bearer " + _token} if auth and _token else {})})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "ignore")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw[:500]

def ensure_root():
    global _token
    for i in range(30):
        code, d = req("POST", "/login", {"username": USER, "password": PASS}, auth=False)
        print("abs login try", code, list(d) if isinstance(d, dict) else str(d)[:200],
              flush=True)
        if code == 200 and isinstance(d, dict):
            user = d.get("user") or {}
            _token = user.get("token") or d.get("token")
            if _token:
                return
        code, d = req("POST", "/init",
                      {"newRoot": {"username": USER, "password": PASS}}, auth=False)
        print("abs init try", code, str(d)[:300], flush=True)
        time.sleep(2)
    raise RuntimeError("audiobookshelf root seed failed (see init/login tries)")

def generate_tracks():
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", "lissen-337", "docker", "audiobooks",
                     "Parity Audiobook")
    os.makedirs(d, exist_ok=True)
    for i in range(1, 13):
        mp3 = os.path.join(d, f"{i:02d} - Chapter {i}.mp3")
        if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
            continue
        r = subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
            "-i", f"sine=frequency={300 + i * 20}:duration=4",
            "-metadata", f"title=Chapter {i}", "-metadata", "album=Parity Audiobook",
            "-metadata", "artist=Parity Author", "-metadata", f"track={i}", mp3],
            capture_output=True, text=True)
        print("ffmpeg chapter", i, r.returncode, flush=True)
        if r.returncode != 0 or not os.path.exists(mp3):
            import wave, struct, math
            wav = os.path.join(d, f"{i:02d} - Chapter {i}.wav")
            with wave.open(wav, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
                w.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(
                    2 * math.pi * (300 + i * 20) * t / 8000))) for t in range(8000 * 4)))
            print("wav fallback", wav, flush=True)

def ensure_library_and_item(timeout=240):
    global _item_id
    generate_tracks()
    code, d = req("GET", "/api/libraries")
    libs = d.get("libraries") if isinstance(d, dict) else []
    print("libraries", code, [(l.get("id"), l.get("name")) for l in (libs or [])], flush=True)
    lib_id = next((l.get("id") for l in (libs or []) if l.get("name") == "Parity Books"), None)
    if not lib_id:
        code, d = req("POST", "/api/libraries",
                      {"name": "Parity Books", "folders": [{"fullPath": "/audiobooks"}],
                       "mediaType": "book", "provider": "google"})
        print("create library", code, str(d)[:800], flush=True)
        lib_id = d.get("id") if isinstance(d, dict) else None
    if lib_id:
        print("scan", req("POST", f"/api/libraries/{lib_id}/scan"), flush=True)
    t0 = time.time()
    while time.time() - t0 < timeout:
        code, d = req("GET", f"/api/libraries/{lib_id}/items?limit=50")
        rows = d.get("results") if isinstance(d, dict) else []
        print("items", code, [(r.get("id"),
              ((r.get("media") or {}).get("metadata") or {}).get("title")) for r in (rows or [])],
              flush=True)
        for r in rows or []:
            title = ((r.get("media") or {}).get("metadata") or {}).get("title") or ""
            if "Parity" in title:
                _item_id = r.get("id")
                return _item_id
        if lib_id:
            req("POST", f"/api/libraries/{lib_id}/scan")
        time.sleep(6)
    raise RuntimeError("audiobookshelf item not indexed (see scan/items dumps)")

def get():
    code, d = req("GET", f"/api/me/progress/{_item_id}")
    print("progress", code, json.dumps(d)[:800], flush=True)
    if code != 200 or not isinstance(d, dict):
        return {"finished": False, "at_start": True}
    ct = d.get("currentTime") or 0
    return {"finished": bool(d.get("isFinished")), "at_start": ct < 5}

def seed():
    ensure_root()
    ensure_library_and_item()
    print("delete progress", req("DELETE", f"/api/me/progress/{_item_id}"), flush=True)
    return get()

def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    if try_tap([], ["Add server", "Add", "Login", "Sign in"], tag + "-add"):
        time.sleep(2)
    set_field(["server", "url", "host", "address"], ["Server", "URL", "Host", "Address"],
              APP_URL, tag + "-server")
    set_field(["username", "user"], ["Username", "User"], USER, tag + "-user")
    set_field(["password"], ["Password"], PASS, tag + "-pass")
    back()
    tap_any(["login", "connect", "save"], ["Log in", "Login", "Connect", "Save", "Sign in"],
            tag + "-login")
    time.sleep(6)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)

def tap_next(tag, i):
    r = dump(f"{tag}-next{i}-probe")
    # Next-track control: desc/rid fallbacks, else rightmost player button.
    for desc in ["Next", "Next track", "Skip next", "Next chapter"]:
        f = find(r, desc=desc)
        if f:
            tap_node(f[0]); print("next via desc", desc, i, flush=True); return
    for rid in ["next", "skip_next", "btn_next"]:
        f = find(r, rid=rid)
        if f:
            tap_node(f[0]); print("next via rid", rid, i, flush=True); return
    print("NEXT control not found, UI", texts(r), flush=True)
    raise RuntimeError(f"next-track control not found at step {i} (explore lock)")

def do_task(tag, second=False):
    tap_any([], ["Parity Audiobook", "Parity Books", "Library", "Audiobooks"], tag + "-book")
    time.sleep(2); dump(tag + "-book-page")
    if second:
        # Alt route: chapter list -> Chapter 12 -> play to natural end.
        if try_tap([], ["Chapters", "Chapter 1"], tag + "-chapters"):
            time.sleep(1.5); dump(tag + "-chapter-list")
            # Chapter 12 may need scrolling.
            try:
                scroll_to("Chapter 12", tag + "-scroll12")
                tap_any([], ["Chapter 12"], tag + "-chapter12")
            except Exception as e:
                print("chapter12 route miss, falling back to next-taps", e, flush=True)
                second = False
        else:
            second = False
    if not second:
        tap_any(["play"], ["Play", "Resume"], tag + "-play")
        time.sleep(3); dump(tag + "-player")
        for i in range(1, 12):  # tracks 2..12
            tap_next(tag, i)
            time.sleep(2)  # let each track start (4s fixture)
            dump(f"{tag}-track{i + 1}")
    # Final track (4s) plays to natural end; standardized sync wait.
    print("waiting final track end + sync", flush=True)
    time.sleep(10); dump(tag + "-ended")
    try_tap(["pause"], ["Pause"], tag + "-pause")
    time.sleep(3); dump(tag + "-final")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
