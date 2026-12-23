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
    code, out = c.json("POST", "/Users/AuthenticateByName",
                       {"Username": USER, "Pw": PASS})
    print("jf auth", code, list(out) if isinstance(out, dict) else out, flush=True)
    if not isinstance(out, dict) or not out.get("AccessToken"):
        raise RuntimeError("jellyfin auth gate: wizard/user seed incomplete")
    _tok[0] = out["AccessToken"]; _uid[0] = out["User"]["Id"]
    c.headers["X-Emby-Token"] = _tok[0]
    return c, _uid[0]

def find_item(c, uid, name):
    code, out = c.json("GET",
        f"/Users/{uid}/Items?Recursive=true&SearchTerm={name}&Fields=UserData,MediaSources")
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
