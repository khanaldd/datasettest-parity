#!/usr/bin/env python3
"""owncloud-1842: public-link password Hello&World sent unencoded by
buggy 2.1.2 (server stores Hello); fixed 2.3.0/website store full.
Seed: WebDAV file parity-share-1842.txt, delete prior shares.
Check: OCS share token + public-link password auth both passwords."""
import os, sys, time, base64, re
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
# TeamD: ANR dialog ("X isn't responding", aerr_wait) ate qbit108 full
# 51299026755 / opentasks829 51299088243. Patch common.dismiss_dialogs
# (used by launch/tap_any/set_field/setup) to tap Wait first.
import common as _common
_orig_dismiss_dialogs = _common.dismiss_dialogs
def _dismiss_anr(r, tag, rounds=5):
    for _i in range(6):
        title = " ".join((n.get("text") or "") for n in nodes(r)
                         if (n.get("resource-id") or "").endswith("alertTitle"))
        if "isn't responding" not in title and "keeps stopping" not in title:
            break
        # Launcher/SystemUI ANR: Close app is safe and unblocks the app.
        # App ANR: Wait (never Close, that kills the arm).
        rid = "aerr_close" if ("Launcher" in title or "System UI" in title
                               or "keeps stopping" in title) else "aerr_wait"
        hit = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(rid)]
        if not hit:
            break
        print("dismissing ANR dialog", title, "via", rid, "at", tag, flush=True)
        tap_node(hit[0]); time.sleep(4); r = dump(tag + "-anr-wait")
    try:
        return _orig_dismiss_dialogs(r, tag, rounds=rounds)
    except Exception as e:
        print("dismiss race ignored", e, flush=True)
        return r
_common.dismiss_dialogs = _dismiss_anr
from api import Client, wait_health
PORT = 12709
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'com.owncloud.android'
FN = "parity-share-1842.txt"
_creds = None
def client():
    global _creds
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404))
    if _creds:
        c.headers["Authorization"] = "Basic " + base64.b64encode(
            f"{_creds[0]}:{_creds[1]}".encode()).decode()
        c.headers["OCS-APIRequest"] = "true"
        return c
    for user, pw in [(USER, PASS), ("admin", "admin"), ("admin", PASS)]:
        cc = Client(BASE)
        cc.headers["Authorization"] = "Basic " + base64.b64encode(
            f"{user}:{pw}".encode()).decode()
        cc.headers["OCS-APIRequest"] = "true"
        code, txt = cc.req("GET", "/ocs/v1.php/cloud/user?format=json")
        print("owncloud auth try", user, code, str(txt)[:200], flush=True)
        if code == 200 and user in str(txt):
            _creds = (user, pw); return cc
    raise RuntimeError("seed gate: ownCloud admin auth failed for parity/admin defaults (compose env ignored by 9.1.1?)")
def _shares(c):
    code, d = c.json("GET", "/ocs/v1.php/apps/files_sharing/api/v1/shares?format=json&path=/" + FN)
    data = ((d.get("ocs") or {}).get("data")) if isinstance(d, dict) else None
    print("shares", code, [{k: v for k, v in x.items() if k != "share_with"} if isinstance(x, dict) else x for x in (data or [])], flush=True)
    return data if isinstance(data, list) else []
def seed(second=False):
    c = client(); user = _creds[0]
    for sh in _shares(c):
        if isinstance(sh, dict) and sh.get("id"):
            print("delete share", sh["id"], c.req("DELETE",
                f"/ocs/v1.php/apps/files_sharing/api/v1/shares/{sh['id']}?format=json")[0], flush=True)
    code, txt = c.req("PUT", f"/remote.php/dav/files/{user}/{FN}",
                      b"parity share 1842\n", {"Content-Type": "text/plain"})
    print("webdav put", code, str(txt)[:200], flush=True)
    if code not in (200, 201, 204):
        # old ownCloud DAV path
        code, txt = c.req("PUT", f"/remote.php/webdav/{FN}",
                          b"parity share 1842\n", {"Content-Type": "text/plain"})
        print("webdav put alt", code, str(txt)[:200], flush=True)
    if second:
        # Second route: public link already exists (seeded via API,
        # no password); app adds password protection to existing
        # share (update-share encode path).
        code, txt = c.req("POST",
            "/ocs/v1.php/apps/files_sharing/api/v1/shares?format=json",
            {"path": "/" + FN, "shareType": 3}, form=True)
        print("seed existing link share", code, str(txt)[:300], flush=True)
    return get()
def _auth_ok(token, pw):
    # Public-link auth routes for ownCloud 9.1 (explore 51344048743:
    # /public.php/dav/files/<token>/ 404, /public.php/webdav 401/404).
    # Try web authenticate flow (cookie session + download), then DAV.
    c = Client(BASE)
    code, html = c.req("GET", f"/index.php/s/{token}")
    print("public share page", code, str(html)[:300], flush=True)
    import re as _re
    m = _re.search(r'name="requesttoken"[^>]*value="([^"]+)"', str(html)) or \
        _re.search(r'data-requesttoken="([^"]+)"', str(html))
    form = {"password": pw}
    if m: form["requesttoken"] = m.group(1)
    for path in (f"/index.php/s/{token}/authenticate",
                 f"/index.php/s/{token}"):
        code, txt = c.req("POST", path, form, form=True)
        print("public authenticate", path, code, str(txt)[:300], flush=True)
        code2, txt2 = c.req("GET", f"/index.php/s/{token}/download")
        print("public download", code2, str(txt2)[:200], flush=True)
        if code2 == 200 and "parity share" in str(txt2):
            return True
    import base64 as _b64
    c2 = Client(BASE)
    auth = _b64.b64encode(f"{token}:{pw}".encode()).decode()
    for path in (f"/public.php/webdav/{FN}",
                 f"/public.php/dav/files/{token}/{FN}"):
        code, txt = c2.req("GET", path, headers={"Authorization": f"Basic {auth}"})
        print("public dav", path, code, str(txt)[:200], flush=True)
        if code == 200 and "parity share" in str(txt):
            return True
    return False
def get():
    c = client(); shares = _shares(c)
    link = [s for s in shares if isinstance(s, dict) and s.get("token")]
    if not link:
        return {"share_password_auth": "no share"}
    token = link[-1]["token"]
    full = _auth_ok(token, "Hello&World"); trunc = _auth_ok(token, "Hello")
    print("auth full/trunc", full, trunc, flush=True)
    if full and not trunc:
        return {"share_password_auth": "Hello&World accepted, Hello rejected"}
    if trunc and not full:
        return {"share_password_auth": "Hello accepted, Hello&World rejected"}
    return {"share_password_auth": f"full={full} trunc={trunc}"}
def do_task(tag, second=False):
    # long-press file -> Share -> public link -> password Hello&World
    for i in range(4):
        r = dump(tag + f"-home{i}"); print("HOME", texts(r), flush=True)
        if any(FN in (n.get("text") or "") for n in nodes(r)):
            break
        swipe("down", tag + f"-refresh{i}"); time.sleep(3)
    try:
        long_press_text(FN, tag + "-longpress")
    except Exception as e:
        print("longpress miss, tap file", e, flush=True)
        tap_any([], [FN], tag + "-file")
    time.sleep(2); dump(tag + "-menu")
    tap_any([], ["Share"], tag + "-share")
    time.sleep(2); r=dump(tag + "-share-screen"); print("SHARE SCREEN",texts(r),flush=True)
    # SHARE LINK OFF switch (rid shareViaLinkSectionSwitch); tapping
    # create/copy link first opened Send-link/search-users dialogs.
    for i in range(4):
        r=dump(tag+f"-share-link{i}"); print("SHARE LINK UI",texts(r),flush=True)
        flat=" ".join((n.get("text") or "") for n in nodes(r))
        if "Password" in flat: break
        sw=[n for n in nodes(r) if "shareViaLink" in (n.get("resource-id") or "") or "SHARE LINK" in (n.get("text") or "")]
        if sw:
            print("tap share link switch",sw[0].get("text"),sw[0].get("checked"),flush=True)
            if sw[0].get("checked")!="true": tap_node(sw[0])
            time.sleep(3); continue
        if "Send link" in flat or "Search users" in flat:
            back(); time.sleep(2); continue
        swipe("up",tag+f"-share-scroll{i}"); time.sleep(1.5)
    # Password protect OFF switch on right (51329797280)
    r=dump(tag+"-pw-protect-probe"); print("PW PROTECT",texts(r),flush=True)
    pp=[n for n in nodes(r) if (n.get("text") or "")=="Password protect"]
    if pp:
        _x,_y=center(pp[0]); adb("shell","input","tap","914",str(_y)); time.sleep(2)
        r=dump(tag+"-pw-protect-on"); print("PW PROTECT ON",texts(r),flush=True)
    time.sleep(1.5); dump(tag + "-password-screen")
    dump(tag + "-before-save")
    # dialog EditText absent from a11y tree (51331967081); tap field
    # coords + type with shell-escaped ampersand
    adb("shell","input","tap","540","810"); time.sleep(0.8)
    adb("shell", r"input text Hello\&World"); time.sleep(1)
    dump(tag+"-password-typed")
    dump(tag + "-before-save2")  # hide_kb back cancels dialog
    tap_any(["save", "done", "confirm", "ok"],
            ["Save", "Done", "Confirm", "Add", "OK"], tag + "-save")
    time.sleep(4); dump(tag + "-after-save")
def arm(apk, tag, second=False):
    before = seed(second=second); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL, user=_creds[0], password=_creds[1])
    for i in range(6):
        time.sleep(5); r=dump(tag + f"-ready{i}"); print("READY",texts(r),flush=True)
        flat=" ".join((n.get("text") or "")+(n.get("content-desc") or "") for n in nodes(r))
        if FN in flat: break
        if "took too long" in flat or "CONNECT" in flat:
            if not try_tap([], ["Refresh connection"], tag+f"-refresh{i}"):
                adb("shell","input","tap","1015","550")
            time.sleep(6); r=dump(tag+f"-refreshed{i}"); print("REFRESHED",texts(r),flush=True)
            try_tap([], ["CONNECT","Connect"], tag+f"-connect{i}")
        else: break
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
