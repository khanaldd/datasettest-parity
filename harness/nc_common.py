"""Nextcloud helpers (LOCAL PREP ONLY, not run, NOT PROVEN).
Made-up accounts only; credentials from common.py env/defaults.
Round4 fixes: wait for / perform web install when installed=false
(jtx-1815 DAV 302s), and install+enable server apps via the real
routes (deck-1720/talk-4248: old appstore path 404, cloud/apps POST
returned HTTP 200 with OCS 998 'app not found' and was read as OK)."""
import os, time, base64, urllib.parse, re, json
from common import *  # noqa: F401,F403
from api import Client, wait_health

def _status(c):
    code, d = c.json("GET", "/status.php")
    return d if isinstance(d, dict) else {}

def _requesttoken(html):
    m = (re.search(r'data-requesttoken="([^"]+)"', html)
         or re.search(r'name="requesttoken"[^>]*value="([^"]+)"', html)
         or re.search(r'"requesttoken"\s*:\s*"([^"]+)"', html)
         or re.search(r"oc_requesttoken\s*=\s*'([^']+)'", html))
    return m.group(1) if m else ""

def ensure_installed(c, user=None, timeout=180):
    """Poll status.php; if installed=false, run the web installer.

    jtx-1815 compose has no SQLITE_DATABASE, so auto-install never
    ran and every DAV call 302-redirected to the installer. Web
    install with sqlite + made-up admin (same creds as Basic auth)."""
    user = user or USER
    t0 = time.time()
    while time.time() - t0 < 60:
        st = _status(c)
        print("nc status", st, flush=True)
        if st.get("installed"):
            return True
        time.sleep(5)
    print("nc not installed; running web installer (sqlite)", flush=True)
    code, html = c.req("GET", "/index.php")
    token = _requesttoken(html if isinstance(html, str) else "")
    print("installer page", code, "token", bool(token), flush=True)
    form = {"adminlogin": user, "adminpass": PASS,
            "directory": "/var/www/html/data", "dbtype": "sqlite",
            "dbname": "nextcloud", "dbhost": "", "dbuser": "",
            "dbpass": "", "install": "true", "requesttoken": token}
    code, html = c.req("POST", "/index.php", form, form=True,
                       headers={"requesttoken": token} if token else None)
    print("installer POST", code, str(html)[:500], flush=True)
    while time.time() - t0 < timeout:
        st = _status(c)
        if st.get("installed"):
            print("nc installed", st, flush=True)
            return True
        time.sleep(5)
    raise RuntimeError(f"nextcloud still not installed after installer: {_status(c)}")

def nc_client(port, user=None):
    c = Client(f"http://127.0.0.1:{port}")
    wait_health(c, "/status.php", want=(200,))
    ensure_installed(c, user=user)
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{user or USER}:{PASS}".encode()).decode()
    c.headers["OCS-APIRequest"] = "true"
    return c

def ensure_user(c, userid):
    code, _ = c.json("POST", "/ocs/v1.php/cloud/users?format=json",
                     {"userid": userid, "password": PASS}, form=True)
    print("ensure_user", userid, code, flush=True)

def _ocs_ok(d):
    """True only on a real OCS success (HTTP 200 + statuscode 998 is
    'app not found', not success -- round4 deck/talk trap)."""
    if not isinstance(d, dict):
        return False
    meta = (d.get("ocs") or {}).get("meta") or {}
    return meta.get("status") == "ok" or meta.get("statuscode") in (100, 200)

def _app_enabled(c, app):
    code, d = c.json("GET", f"/ocs/v1.php/cloud/apps/{app}?format=json")
    print("app info", app, code, str(d)[:400], flush=True)
    if not _ocs_ok(d):
        return False
    data = (d.get("ocs") or {}).get("data") or {}
    if isinstance(data, dict) and "enabled" in data:
        return bool(data["enabled"])
    return True  # OCS ok and no enabled flag: app present/enabled

def _web_session(c, user=None):
    """Log in via the web form; return requesttoken for settings POSTs."""
    user = user or USER
    code, html = c.req("GET", "/login")
    token = _requesttoken(html if isinstance(html, str) else "")
    code, html = c.req("POST", "/login",
                       {"user": user, "password": PASS,
                        "requesttoken": token, "timezone": "UTC"},
                       form=True)
    print("web login", code, flush=True)
    code, html = c.req("GET", "/settings/apps")
    token = _requesttoken(html if isinstance(html, str) else "") or token
    print("settings/apps", code, "token", bool(token), flush=True)
    return token

def enable_app(c, app):
    """Install (from appstore if needed) + enable a server app.

    Ladder: already-enabled check -> modern OCS appstore enable
    (POST /ocs/v2.php/apps/appstore/api/v1/apps/enable {appId}) ->
    bundled-app OCS enable (POST /ocs/v1.php/cloud/apps/{app}) ->
    legacy settings route (POST /index.php/settings/apps/enable
    {appIds:[app]}, NC<=33, session+requesttoken, password-confirm
    retry). Verified by re-reading app info; returns bool."""
    if _app_enabled(c, app):
        print("enable_app already enabled", app, flush=True)
        return True
    attempts = [
        ("ocs-appstore", lambda: c.json(
            "POST", "/ocs/v2.php/apps/appstore/api/v1/apps/enable?format=json",
            {"appId": app, "groups": []})),
        ("ocs-cloud", lambda: c.json(
            "POST", f"/ocs/v1.php/cloud/apps/{app}?format=json", {}, form=True)),
    ]
    for name, fn in attempts:
        code, d = fn()
        print("enable_app", app, name, code, str(d)[:400], flush=True)
        if _ocs_ok(d) or _app_enabled(c, app):
            return True
    # Legacy settings route with a real web session.
    try:
        token = _web_session(c)
        for confirm in (False, True):
            if confirm:
                code, _ = c.req("POST", "/index.php/login/confirm-password",
                                {"password": PASS, "requesttoken": token},
                                form=True, headers={"requesttoken": token})
                print("confirm-password", code, flush=True)
                token = _web_session(c) or token
            code, d = c.json("POST", "/index.php/settings/apps/enable",
                             {"appIds": [app], "groups": []},
                             headers={"requesttoken": token})
            print("enable_app", app, "legacy-settings", code,
                  str(d)[:400], flush=True)
            if _app_enabled(c, app):
                return True
    except Exception as e:
        print("enable_app legacy-settings error", app, e, flush=True)
    print("enable_app FAILED", app,
          "(appstore unreachable or app incompatible; seed gate)", flush=True)
    return False

def dav(c, method, path, body=None, depth=None, ctype="application/xml"):
    h = {"Content-Type": ctype}
    if depth is not None:
        h["Depth"] = str(depth)
    return c.req(method, path, body, h)

def hrefs(txt):
    return re.findall(r"<d:href>([^<]+)</d:href>", txt)

def companion_login(tag, port, pkg="com.nextcloud.client"):
    """Deck SSO: install Files companion (COMPANION_APK env) and sign in there
    first; Deck then picks the account. Gate if env missing."""
    apk = os.environ.get("COMPANION_APK", "")
    if not apk:
        print("COMPANION GATE: COMPANION_APK not set; Deck SSO sign-in may fail",
              flush=True)
        return False
    install_discover(apk, tag + "-companion", pkg)
    launch(pkg, tag + "-companion")
    setup_server_login(tag + "-companion", f"http://10.0.2.2:{port}")
    time.sleep(4); dump(tag + "-companion-ready")
    return True

def find_id(obj, title):
    """Recursively find dict with title/name==title, return its id."""
    if isinstance(obj, dict):
        if obj.get("title") == title or obj.get("name") == title:
            return obj.get("id")
        for v in obj.values():
            r = find_id(v, title)
            if r is not None:
                return r
    if isinstance(obj, list):
        for v in obj:
            r = find_id(v, title)
            if r is not None:
                return r
    return None

def find_card(obj, title):
    if isinstance(obj, dict):
        if obj.get("title") == title and ("color" in obj or "description" in obj):
            return obj
        for v in obj.values():
            r = find_card(v, title)
            if r:
                return r
    if isinstance(obj, list):
        for v in obj:
            r = find_card(v, title)
            if r:
                return r
    return None
