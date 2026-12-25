"""Jellyfin helpers for batch8 (LOCAL PREP ONLY, not run, NOT PROVEN).
Made-up account only; token in memory, never printed. Startup-wizard and
library seeding are explore-lock gates (fixture in MEDIA volume)."""
import os
from common import USER, PASS
from api import Client, wait_health

_tok = [None]; _uid = [None]

def jf(port):
    c = Client(f"http://127.0.0.1:{port}")
    wait_health(c, "/System/Info/Public", want=(200,))
    return c

def auth(port):
    c = jf(port)
    if _tok[0]:
        c.headers["X-Emby-Token"] = _tok[0]; return c, _uid[0]
    # First-run wizard. findroid-406 explore 51286886656: POST
    # /Startup/User -> 500 (placeholder first user does not exist until
    # GET /Startup/User creates it), then the old code POSTed
    # /Startup/Complete anyway, locking the wizard with no usable user
    # (auth 401). Fix: GET first, retry POST, Complete ONLY on success,
    # skip wizard entirely if already completed.
    code, info = c.json("GET", "/System/Info/Public")
    done = isinstance(info, dict) and info.get("StartupWizardCompleted")
    print("jf wizard completed?", done, flush=True)
    if not done:
        print("startup /Startup/Configuration",
              c.json("POST", "/Startup/Configuration",
                     {"ServerName": "parity", "UICulture": "en-US"})[0],
              flush=True)
        user_ok = False
        for i in range(10):
            print("startup GET /Startup/User",
                  c.json("GET", "/Startup/User")[0], flush=True)
            code, out = c.json("POST", "/Startup/User",
                               {"Name": USER, "Password": PASS})
            print("startup POST /Startup/User", i, code,
                  str(out)[:200], flush=True)
            if code in (200, 204):
                user_ok = True; break
            import time; time.sleep(3)
        if not user_ok:
            raise RuntimeError("jellyfin wizard gate: /Startup/User never "
                               "accepted (wizard left open, not completed)")
        print("startup /Startup/RemoteAccess",
              c.json("POST", "/Startup/RemoteAccess",
                     {"EnableRemoteAccess": True,
                      "EnableAutomaticPortMapping": False})[0], flush=True)
        print("startup /Startup/Complete",
              c.json("POST", "/Startup/Complete", {})[0], flush=True)
    c.headers["X-Emby-Authorization"] = (
        'MediaBrowser Client="Parity", Device="parity", '
        'DeviceId="parity-device", Version="1.0"')
    import json as _json
    code, _txt = c.req("POST", "/Users/AuthenticateByName",
                       {"Username": USER, "Pw": PASS})
    # req() prints body; token is made-up/disposable but keep future
    # logs clean by re-authing is not possible -- print only keys below.
    try:
        out = _json.loads(_txt)
    except Exception:
        out = {}
    print("jf auth", code, list(out) if isinstance(out, dict) else out, flush=True)
    if not isinstance(out, dict) or not out.get("AccessToken"):
        raise RuntimeError("jellyfin auth gate: wizard/user seed incomplete")
    _tok[0] = out["AccessToken"]; _uid[0] = out["User"]["Id"]
    c.headers["X-Emby-Token"] = _tok[0]
    return c, _uid[0]

def find_item(c, uid, name):
    import urllib.parse
    code, out = c.json("GET",
        f"/Users/{uid}/Items?Recursive=true&SearchTerm="
        f"{urllib.parse.quote(name)}&Fields=UserData,MediaSources")
    items = out.get("Items", []) if isinstance(out, dict) else []
    print("find_item", name, code, [(i.get("Id"), i.get("Name")) for i in items],
          flush=True)
    if not items:
        raise RuntimeError(f"fixture gate: item {name!r} not in library (MEDIA_DIR seed)")
    return items[0]

def userdata(c, uid, item_id):
    code, out = c.json("GET", f"/Users/{uid}/Items/{item_id}")
    ud = out.get("UserData", {}) if isinstance(out, dict) else {}
    print("userdata", code, ud, flush=True)
    return {"Played": ud.get("Played"),
            "PlaybackPositionTicks": ud.get("PlaybackPositionTicks"),
            "resume_ms": (ud.get("PlaybackPositionTicks") or 0) / 10000}

def reset_userdata(c, uid, item_id):
    print("reset played", c.req("DELETE",
          f"/Users/{uid}/PlayedItems/{item_id}")[0], flush=True)
    return userdata(c, uid, item_id)

def generate_fixture(case, duration_s, subtitles=False):
    """Write Parity Movie.mp4 into cases/<case>/docker/media (bind-mounted
    /media:ro). 51291982099/51291967080: jf-media was an empty named
    volume, no library/fixture seed existed at all, so find_item could
    never succeed even after the SearchTerm quoting fix. 1fps testsrc +
    silent audio keeps a 20-60min runtime tiny; jellyfin-565 also gets
    an embedded subtitle stream (its HARD gate)."""
    import subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", case, "docker", "media")
    os.makedirs(d, exist_ok=True)
    # CONT2B1 jellyfin-565: report file was .mkv; mp4/mov_text gave
    # DirectPlay+correct resume in buggy (51759639291). MKV+SRT.
    mp4 = os.path.join(d, "Parity Movie.mkv" if subtitles
                       else "Parity Movie.mp4")
    if os.path.exists(mp4) and os.path.getsize(mp4) > 100000:
        print("fixture exists", mp4, os.path.getsize(mp4), flush=True)
        return mp4
    cmd = ["ffmpeg", "-y", "-f", "lavfi",
           "-i", f"testsrc=size=320x240:rate=1:duration={duration_s}",
           "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={duration_s}"]
    if subtitles:
        srt = os.path.join(d, "parity.srt")
        with open(srt, "w") as f:
            f.write("1\n00:00:01,000 --> 00:19:59,000\nParity subtitle\n")
        cmd += ["-i", srt]
    cmd += ["-map", "0:v", "-map", "1:a"]
    if subtitles:
        cmd += ["-map", "2:s", "-c:s", "microdvd",
                "-metadata:s:s:0", "language=eng",
                "-disposition:s:0", "default"]
    cmd += ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "35",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("ffmpeg fixture", case, duration_s, r.returncode,
          (r.stderr or "")[-400:], flush=True)
    if r.returncode != 0 or not os.path.exists(mp4):
        raise RuntimeError(f"fixture gate: ffmpeg failed for {case} "
                           "(workflow installs ffmpeg on the runner)")
    return mp4

def ensure_library(c):
    code, libs = c.json("GET", "/Library/VirtualFolders")
    names = [l.get("Name") for l in libs] if isinstance(libs, list) else []
    print("jf libraries", code, names, flush=True)
    if "Movies" not in names:
        code, out = c.json(
            "POST",
            "/Library/VirtualFolders?name=Movies&collectionType=movies"
            "&refreshLibrary=true",
            {"LibraryOptions": {"EnableRealtimeMonitor": True,
                                "PathInfos": [{"Path": "/media"}]}})
        print("jf create library", code, str(out)[:300], flush=True)
    print("jf refresh", c.req("POST", "/Library/Refresh")[0], flush=True)

def ensure_item(port, case, name, duration_s, subtitles=False, timeout=300):
    """auth + fixture + library + poll until the item is indexed."""
    import time
    generate_fixture(case, duration_s, subtitles=subtitles)
    c, uid = auth(port)
    ensure_library(c)
    t0 = time.time()
    while True:
        try:
            return c, uid, find_item(c, uid, name)
        except RuntimeError:
            if time.time() - t0 > timeout:
                raise
            print("jf item not indexed yet, refresh+wait", flush=True)
            c.req("POST", "/Library/Refresh")
            time.sleep(10)
