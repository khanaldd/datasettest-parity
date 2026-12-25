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
APP_USER, APP_PASS = "shiori", "gopher"  # disposable default owner; parity create/login 400 in 51294336132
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
    # Disposable default owner; parity create/login returned 400 (51294336132).
    code, d = c.json("POST", "/api/v1/auth/login",
                     {"username": APP_USER, "password": APP_PASS, "remember_me": True})
    print("login default-owner", code, list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
    _token = _extract(d, ["token"]); _session = _extract(d, ["session", "session_id"])
    if not _token:
        raise RuntimeError(f"seed gate: shiori default-owner login failed code={code}")
    c.headers["Authorization"] = "Bearer " + _token
    if _session: c.headers["X-Session-Id"] = _session
    _client = c; return c
def _bookmarks(c):
    for path in ["/api/bookmarks", "/api/v1/bookmarks"]:  # v1 returns SPA HTML (51350376613)
        code, d = c.json("GET", path)
        print("bookmarks", path, code, str(d)[:700], flush=True)
        if code == 200:
            rows = d.get("message", d) if isinstance(d, dict) else d
            if isinstance(rows, dict):
                rows = rows.get("bookmarks") or []
            if isinstance(rows, list):
                return path, rows
    return None, []
def seed():
    # 51806909550: DELETE /api/bookmarks/{id} returned 200 but the
    # bookmark persisted, so fixed/website arms deduped against the
    # buggy title and read wrong. Proven shiori-49 seed deletes via
    # DELETE /api/bookmarks with body [id]. Verify gone, else gate.
    c = client()
    for _ in range(5):
        path, rows = _bookmarks(c)
        hits = [r for r in rows if isinstance(r, dict) and URL in str(r.get("url", ""))]
        if not hits:
            break
        bid = hits[0].get("id")
        for method, p, body in [("DELETE", "/api/bookmarks", [bid]),
                                ("DELETE", "/api/v1/bookmarks", {"ids": [bid]}),
                                ("DELETE", f"/api/bookmarks/{bid}", None)]:
            code, d = c.json(method, p, body)
            print("delete try", p, body, code, str(d)[:200], flush=True)
            if get().get("title") is None:
                break
    if get().get("title") is not None:
        raise RuntimeError("seed gate: prior example.com bookmark could not be deleted")
    print("EGRESS GATE: example.com reachable from emulator+container; Firefox companion via COMPANION_APK", flush=True)
    return get()
def get():
    c = client(); path, rows = _bookmarks(c)
    out = [{"id": r.get("id"), "title": r.get("title"), "url": r.get("url")} for r in rows if isinstance(r, dict) and URL in str(r.get("url",""))]
    print("shiori bookmarks", out, flush=True); return {"title": out[0]["title"] if out else None}
def resolve_firefox():
    """Download Firefox x86_64 APK in-runner from Mozilla archive listing
    (companion not pinned in case.json). Prints listing candidates."""
    import urllib.request, urllib.parse
    if os.path.exists("/tmp/firefox-x86_64.apk") and os.path.getsize("/tmp/firefox-x86_64.apk")>100000000:
        print("firefox cached", os.path.getsize("/tmp/firefox-x86_64.apk"), flush=True)
        return "/tmp/firefox-x86_64.apk"
    bases = ["https://archive.mozilla.org/pub/fenix/releases/162.0.2/android/fenix-162.0.2-android-x86_64/",
             "https://archive.mozilla.org/pub/fenix/releases/162.0.2/android/"]
    for base in bases:
        try:
            req = urllib.request.Request(base, headers={"User-Agent": "Mozilla/5.0"})
            html = urllib.request.urlopen(req, timeout=60).read().decode(errors="ignore")
            hrefs = re.findall(r'href="([^"]+\.apk)"', html)
            print("firefox listing html", html[:1200].replace("\n", " "), flush=True)
            print("firefox listing", base, hrefs[:10], flush=True)
            pick = [h for h in hrefs if "x86_64" in h] or hrefs
            if pick:
                url = urllib.parse.urljoin(base, pick[0])
                dest = "/tmp/firefox-x86_64.apk"
                print("firefox download", url, flush=True)
                urllib.request.urlretrieve(url, dest)
                print("firefox size", os.path.getsize(dest), flush=True)
                return dest
        except Exception as e:
            print("firefox resolve miss", base, repr(e)[:200], flush=True)
    raise RuntimeError("companion gate: Firefox x86_64 APK not resolvable from Mozilla archive listing")


def _edits(r):
    import re as _re
    edits = [n for n in nodes(r) if "EditText" in n.get("class","")]
    def _y(n):
        m=_re.match(r"\[(\d+),(\d+)\]", n.get("bounds") or ""); return int(m.group(2)) if m else 0
    edits.sort(key=_y); return edits

def fix_login(tag):
    # 51800515127: generic label login typed password into Server field
    # on fixed UI ("Server reachable" row shifts fields; floating labels
    # mislead set_field_by_label), and stale-bounds redo shifted again
    # under the keyboard. Custom login: re-dump before EVERY field,
    # tap by current y-order, hide keyboard between fields, verify
    # visible server/user values before submit.
    for attempt in range(3):
        r = dump(tag+f"-login-check{attempt}")
        ts = [x[0] for x in texts(r)]
        if len(_edits(r)) < 3 and not any(t in ts for t in ("Sign in", "Log in")):
            print("login ok", ts[:8], flush=True); return
        for i, val in enumerate([APP_URL, APP_USER, APP_PASS]):
            for retry in range(2):
                r = dump(tag+f"-login-f{i}-{retry}")
                edits = _edits(r)
                print("login field", i, [(e.get("text"), e.get("bounds")) for e in edits], flush=True)
                if len(edits) < 3: break
                tap_node(edits[i]); time.sleep(1)
                clear_field(); type_value(val); time.sleep(1)
                hide_kb(); time.sleep(1)
                r = dump(tag+f"-login-f{i}-verify")
                vals = [e.get("text") for e in _edits(r)]
                print("login vals", vals, flush=True)
                if i == 2 or (len(vals) > i and vals[i] == val): break
        if not try_tap([], ["Sign in", "Log in"], tag+f"-login-submit{attempt}"):
            return
        time.sleep(6)
        r = dump(tag+f"-login-after{attempt}")
        ts = [x[0] for x in texts(r)]
        print("login after", ts[:8], flush=True)
        if not any(t in ts for t in ("Sign in", "Log in")):
            return
    raise RuntimeError("login gate: still on login screen after custom login")

def do_task(tag, second=False):
    # sign in to Shiori first (setup), then Firefox share flow is the task
    fix_login(tag); dump(tag+"-shiori-ready")
    comp = os.environ.get("COMPANION_APK", "")
    if not comp or not os.path.exists(comp):
        comp = resolve_firefox()
    # 51768117762: reinstalling Firefox each arm reset onboarding and
    # blank-UI relaunch hung to timeout. Install once, keep state.
    r = adb("shell", "pm", "list", "packages", "org.mozilla.firefox")
    if "org.mozilla.firefox" not in (r.stdout or ""):
        install_discover(comp, tag+"-firefox", "org.mozilla.firefox")
    else:
        print("firefox already installed, keep onboarded state", flush=True)
    launch("org.mozilla.firefox", tag+"-ff"); time.sleep(4)
    for i in range(5):
        r = dump(tag+f"-ff-home{i}"); print("FF UI", texts(r), flush=True)
        if find(r, substr="Search or enter address"): break
        if not try_tap([], ["Continue", "Start browsing", "Not now", "Skip",
                            "Use Firefox as default", "Maybe later", "Cancel"], tag+f"-ff-onboard{i}"):
            break
        time.sleep(2)
    for attempt in range(3):
        r = dump(tag + f"-ff-ready{attempt}")
        if texts(r):
            break
        print("firefox blank, relaunch", attempt, flush=True)
        adb("shell", "am", "force-stop", "org.mozilla.firefox"); time.sleep(2)
        launch("org.mozilla.firefox", tag + f"-ff-relaunch{attempt}"); time.sleep(6)
    set_field(["url","address","search"], ["Search or enter address", "Address"], URL, tag+"-ff-url")
    adb("shell","input","keyevent","KEYCODE_ENTER"); time.sleep(8); dump(tag+"-ff-page")
    tap_any(["menu"], ["Menu", "More options"], tag+"-ff-menu"); time.sleep(2); dump(tag+"-ff-menu-open")
    tap_any([], ["Share"], tag+"-ff-share"); time.sleep(3); dump(tag+"-share-sheet")
    tap_any([], ["Shiori"], tag+"-pick-shiori"); time.sleep(4); dump(tag+"-shiori-editor")  # BUG STEP title extraction
    for t in (["reading", "parity"] if second else ["parity", "reading"]):
        try:
            set_field(["tag"], ["Tags", "Add tag"], t, tag+"-tag-"+t)
            try_tap([], ["Add", "Confirm", t], tag+"-tag-confirm-"+t); time.sleep(1.5); dump(tag+"-tagged-"+t)
        except Exception as e: print("tag miss", t, e, flush=True)
    for lab in (["Make public", "Public", "Create archive", "Archive"] if second else ["Create archive", "Archive", "Make public", "Public"]):
        try: toggle_near(lab, True, tag+"-"+lab.lower().replace(" ","-"))
        except Exception as e: print("toggle miss", lab, e, flush=True)
    hide_kb(); time.sleep(1)
    dump(tag+"-before-save")
    # 51344873078: keyboard covered Add bookmark; tap exact label now.
    tap_any([], ["Add bookmark"], tag+"-save"); time.sleep(6); dump(tag+"-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    # 51790182931 fixed-1: session from buggy version invalid in fixed app
    adb("shell","pm","clear",pkg); time.sleep(2)
    launch(pkg, tag)
    pass  # Shiori login inside do_task before Firefox share
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
