#!/usr/bin/env python3
"""shiori-53: Firefox share saves URL as bookmark title; right Example Domain (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12920, "com.desarrollodroide.pagekeeper"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

URL = "https://example.com/"
_client, _token, _session = None, None, None
def _extract(d, keys):
    if isinstance(d, dict):
        for k in keys:
            if d.get(k): return d[k]
        for v in d.values():
            t = _extract(v, keys)
            if t: return t
    return None
def client():
    global _client, _token, _session
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403,404))
    # v1.8.0 account seed explore-lock (cf shiori-49): first-run owner, legacy create, then parity login
    for user, pw in [(USER, PASS), ("shiori", "gopher")]:
        code, d = c.json("POST", "/api/v1/auth/login", {"username": user, "password": pw, "remember_me": True})
        print("login", user, code, list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
        _token = _extract(d, ("token","access_token","jwt")); _session = _extract(d, ("session","sessionId"))
        if _token and user == USER: break
        if _token and user == "shiori":
            h = {"X-Session-Id": _session or "", "Authorization": "Bearer " + _token}
            # 51294336132: legacy /api/accounts returned HTML 200 and
            # created nothing. v1 route + owner boolean + Bearer.
            print("create parity account", c.json("POST", "/api/v1/accounts", {"username": USER, "password": PASS, "owner": True}, h)[0], flush=True)
            code, d = c.json("POST", "/api/v1/auth/login", {"username": USER, "password": PASS, "remember_me": True})
            _token = _extract(d, ("token","access_token","jwt")); _session = _extract(d, ("session","sessionId"))
            print("parity login", code, "token" if _token else str(d)[:240], flush=True)
    if _token: c.headers["Authorization"] = "Bearer " + _token  # memory only
    else: raise RuntimeError("seed gate: parity login still failing after v1 account create (51294336132); do not launch app into HTTP 400 dialog")
    _client = c; return c
def _bookmarks(c):
    for path in ["/api/v1/bookmarks", "/api/bookmarks"]:
        code, d = c.json("GET", path)
        print("bookmarks", path, code, str(d)[:700], flush=True)
        if code == 200:
            rows = d.get("message", d) if isinstance(d, dict) else d
            return path, rows if isinstance(rows, list) else []
    return None, []
def seed():
    c = client(); path, rows = _bookmarks(c)
    for r in rows:
        if isinstance(r, dict) and URL in str(r.get("url", "")):
            print("delete prior bookmark", r.get("id"), c.req("DELETE", f"{path}/{r.get('id')}")[0], flush=True)
    print("EGRESS GATE: example.com reachable from emulator+container; Firefox companion via COMPANION_APK", flush=True)
    return get()
def get():
    c = client(); path, rows = _bookmarks(c)
    out = [{"id": r.get("id"), "title": r.get("title"), "url": r.get("url")} for r in rows if isinstance(r, dict) and URL in str(r.get("url",""))]
    print("shiori bookmarks", out, flush=True); return {"bookmarks": out}
def do_task(tag, second=False):
    # sign in to Shiori first (setup), then Firefox share flow is the task
    setup_server_login(tag+"-shiori", APP_URL); time.sleep(4); dump(tag+"-shiori-ready")
    comp = os.environ.get("COMPANION_APK", "")
    if comp:
        install_discover(comp, tag+"-firefox", "org.mozilla.firefox")
    else:
        raise RuntimeError("companion gate: COMPANION_APK (Firefox) not pinned/set; share source missing, exact x86_64 APK URL/size unverified")
    launch("org.mozilla.firefox", tag+"-ff"); time.sleep(4); dump(tag+"-ff-home")
    set_field(["url","address","search"], ["Search or enter address", "Address"], URL, tag+"-ff-url")
    adb("shell","input","keyevent","KEYCODE_ENTER"); time.sleep(8); dump(tag+"-ff-page")
    tap_any(["menu"], ["Menu", "More options"], tag+"-ff-menu"); time.sleep(2); dump(tag+"-ff-menu-open")
    tap_any([], ["Share"], tag+"-ff-share"); time.sleep(3); dump(tag+"-share-sheet")
    tap_any([], ["Shiori"], tag+"-pick-shiori"); time.sleep(4); dump(tag+"-shiori-editor")  # BUG STEP title extraction
    for t in ["parity", "reading"]:
        try:
            set_field(["tag"], ["Tags", "Add tag"], t, tag+"-tag-"+t)
            try_tap([], ["Add", "Confirm", t], tag+"-tag-confirm-"+t); time.sleep(1.5); dump(tag+"-tagged-"+t)
        except Exception as e: print("tag miss", t, e, flush=True)
    for lab in ["Create archive", "Archive", "Make public", "Public"]:
        try: toggle_near(lab, True, tag+"-"+lab.lower().replace(" ","-"))
        except Exception as e: print("toggle miss", lab, e, flush=True)
    dump(tag+"-before-save")
    tap_any(["save"], ["Save"], tag+"-save"); time.sleep(6); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    pass  # Shiori login inside do_task before Firefox share
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
