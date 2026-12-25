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
    # Remember whose Basic auth this is: enable_app's web-session
    # fallback must log in as the same (admin) user, not USER.
    c.user = user or USER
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

def verify_app(c, app, attempts=1):
    """True only on positive evidence the app is actually enabled.

    connectyou-104 51717238489: legacy-settings enable returned
    HTTP 200 {'data': {'update_required': False}} and the old check
    accepted OCS app-info 'ok' with no 'enabled' flag as enabled,
    so enable_app returned True and the occ fallback never ran.
    An enable route's 200 / OCS-ok metadata is NOT proof: appstore
    metadata can be readable for an app that is not enabled, and
    /apps/{app}/ can still serve 'Page not found'.

    Evidence, strongest first: app id in the OCS enabled-apps list
    (GET /ocs/v1.php/cloud/apps?filter=enabled) or an explicit
    enabled=true in app info; otherwise OCS-ok app info plus a
    live UI route (GET /apps/{app}/ 200, not 'Page not found', not
    the login page), with capabilities as tiebreaker when the UI
    check is inconclusive (login redirect). A dead UI route
    (404 / 'Page not found') overrides every other signal.
    attempts>1 polls briefly for route registration lag after an
    install/enable.

    connectyou-104 51718243302: contacts WAS enabled (legacy
    enable installed it; occ app:install 'already installed',
    app:enable 'already enabled'; app info ocs_ok id=contacts
    enabled=None -- NC26 sends no enabled flag; /apps/contacts/
    200 ui_ok) yet verify_app stayed False on every attempt.
    Cause: NC26's enabled-list body is data={'apps': [...ids...]}
    (contacts present in the raw body), but the parser only
    accepted data as a bare list, so ids=[] and in_enabled=False
    vetoed the live-UI branch. Parse the {'apps': [...]} shape
    (and dict-entry variants); an unparseable/empty list shape is
    inconclusive (None), never a hard False; and OCS-ok app info
    naming this app plus a live UI route verifies even if the
    enabled list disagrees -- the UI actually loading is what
    the website oracle needs."""
    for attempt in range(attempts):
        code, d = c.json("GET",
                         f"/ocs/v1.php/cloud/apps/{app}?format=json")
        data = (d.get("ocs") or {}).get("data") \
            if isinstance(d, dict) else None
        if not isinstance(data, dict):
            data = {}
        ocs_ok = _ocs_ok(d)
        enabled_flag = data.get("enabled", None)
        print("app info", app, code, "ocs_ok", ocs_ok,
              "id", data.get("id"), "enabled", enabled_flag,
              flush=True)
        # Enabled-apps list: explicit membership, or explicit absence.
        # NC26 shape (51718243302 raw body): data={"apps": [ids...]};
        # other versions: data=[ids...] or data=[{"id": ...}, ...].
        # Only a successfully parsed non-empty id list can yield
        # in_enabled=False; unknown/empty shapes stay None so a
        # parser miss cannot veto a live UI (the 51718243302 bug:
        # contacts was in data.apps, parser read ids=[]).
        in_enabled = None
        code, d = c.json(
            "GET", "/ocs/v1.php/cloud/apps?format=json&filter=enabled")
        if _ocs_ok(d):
            listed = (d.get("ocs") or {}).get("data")
            if isinstance(listed, dict):
                listed = listed.get("apps")
            ids = [x.get("id") if isinstance(x, dict) else x
                   for x in listed] if isinstance(listed, list) else []
            ids = [i for i in ids if isinstance(i, str) and i]
            if ids:
                in_enabled = app in ids
        print("app enabled-list", app, code, "in_enabled", in_enabled,
              flush=True)
        # Live UI route: dead route is a hard negative.
        ucode, html = c.req("GET", f"/apps/{app}/")
        html = html if isinstance(html, str) else ""
        page_not_found = "Page not found" in html
        login_page = bool(re.search(r"<title>\s*Login\b", html)) \
            or 'id="login-form"' in html
        ui_absent = ucode == 404 or page_not_found
        ui_ok = ucode == 200 and not page_not_found and not login_page
        print("app ui", app, ucode, "ui_ok", ui_ok,
              "ui_absent", ui_absent, "login_page", login_page,
              flush=True)
        if ui_absent:
            verdict = False
        elif in_enabled or (ocs_ok and enabled_flag is True):
            verdict = True
        elif ocs_ok and enabled_flag is not False and ui_ok \
                and (data.get("id") == app
                     or in_enabled is not False):
            # Live UI + OCS-ok app info for this app (NC26:
            # enabled=None, no flag) verifies; enabled-list
            # absence does not veto a UI that actually loads
            # (51718243302). Dead UI above still hard-fails, so
            # the 51717238489 not-installed trap stays closed.
            verdict = True
        elif ocs_ok and enabled_flag is not False \
                and in_enabled is not False:
            # UI inconclusive (e.g. login redirect): capabilities
            # key presence is the remaining positive evidence.
            code, d = c.json(
                "GET", "/ocs/v1.php/cloud/capabilities?format=json")
            caps = (((d.get("ocs") or {}).get("data") or {})
                    .get("capabilities") or {}) \
                if isinstance(d, dict) else {}
            verdict = app in caps
            print("app capabilities", app, code,
                  "present", verdict, flush=True)
        else:
            verdict = False
        print("verify_app", app, "attempt", attempt, verdict,
              flush=True)
        if verdict or attempt == attempts - 1:
            return verdict
        time.sleep(2)
    return False

def _app_enabled(c, app):
    return verify_app(c, app)

def _settings_token(c, fallback=""):
    code, html = c.req("GET", "/settings/apps")
    token = _requesttoken(html if isinstance(html, str) else "") or fallback
    print("settings/apps", code, "token", bool(token), flush=True)
    return token

def _web_session(c, user=None):
    """Log in via the web form; return requesttoken for settings POSTs.

    Default to the client's own user (nc_client sets c.user): the
    connectyou-104 website run 51715853152 created the client as
    parityadmin but this logged in as USER (parity, non-admin), so
    every /settings/apps call 403'd 'Logged in user must be an
    admin' and the not-yet-installed contacts app never enabled."""
    user = user or getattr(c, "user", None) or USER
    code, html = c.req("GET", "/login")
    token = _requesttoken(html if isinstance(html, str) else "")
    code, html = c.req("POST", "/login",
                       {"user": user, "password": PASS,
                        "requesttoken": token, "timezone": "UTC"},
                       form=True)
    print("web login", user, code, flush=True)
    return _settings_token(c, token)

def enable_app(c, app):
    """Install (from appstore if needed) + enable a server app.

    Ladder: already-enabled check -> modern OCS appstore enable
    (POST /ocs/v2.php/apps/appstore/api/v1/apps/enable {appId}) ->
    bundled-app OCS enable (POST /ocs/v1.php/cloud/apps/{app}) ->
    legacy settings routes (POST /index.php/settings/apps/install
    {appId} then /enable {appIds:[app]}, NC<=33, admin
    session+requesttoken, password-confirm retry) -> occ
    app:install+app:enable in the container publishing the
    client's port (deck-204/notes/talk proven route; last resort
    so cases that enable over HTTP are unchanged).
    After EVERY route the result is verify_app() (enabled-list /
    explicit enabled flag / live /apps/{app}/ route), never the
    route's own HTTP 200: connectyou-104 51717238489 legacy-settings
    enable returned 200 {'data': {'update_required': False}}, the
    old OCS-ok-with-no-enabled-flag check read that as enabled, and
    the occ fallback never ran. Unverified -> next rung, occ last;
    still unverified after occ -> False (seed gate raises).
    connectyou-104 51715853152: contacts is not bundled in the
    NC26 apache image (OCS 998 'app was not found'), the OCS
    appstore path 404'd, and the settings route 403'd because
    _web_session logged in as the non-admin USER; no install
    step existed at all, so /apps/contacts/ served 'Page not
    found'. Install must precede enable for non-bundled apps."""
    if verify_app(c, app):
        print("enable_app already enabled (verified)", app, flush=True)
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
        # Route response alone proves nothing (200 + OCS 998 /
        # update_required:false traps); only verify_app counts.
        if verify_app(c, app, attempts=3):
            print("enable_app", app, "via", name, "(verified)",
                  flush=True)
            return True
        print("enable_app", app, name,
              "unverified; falling through", flush=True)
    # Legacy settings routes with a real (admin) web session:
    # install from the appstore first, then enable. Enable alone
    # cannot conjure a non-bundled app (contacts on NC26).
    try:
        token = _web_session(c)
        for confirm in (False, True):
            if confirm:
                for path in ("/login/confirm-password",
                             "/index.php/login/confirm-password"):
                    code, _ = c.req("POST", path,
                                    {"password": PASS,
                                     "requesttoken": token},
                                    form=True,
                                    headers={"requesttoken": token})
                    print("confirm-password", path, code, flush=True)
                    if code in (200, 204):
                        break
                # Refresh token only; a full re-login can drop the
                # password-confirmation timestamp just earned.
                token = _settings_token(c, token)
            code, d = c.json("POST", "/index.php/settings/apps/install",
                             {"appId": app},
                             headers={"requesttoken": token})
            print("enable_app", app, "legacy-install", code,
                  str(d)[:400], flush=True)
            if verify_app(c, app, attempts=3):
                print("enable_app", app,
                      "via legacy-install (verified)", flush=True)
                return True
            code, d = c.json("POST", "/index.php/settings/apps/enable",
                             {"appIds": [app], "groups": []},
                             headers={"requesttoken": token})
            print("enable_app", app, "legacy-settings", code,
                  str(d)[:400], flush=True)
            # 51717238489: this returned 200
            # {'data': {'update_required': False}}; that body is not
            # evidence. Unverified here -> password-confirm retry,
            # then occ app:install+enable below.
            if verify_app(c, app, attempts=3):
                print("enable_app", app,
                      "via legacy-settings (verified)", flush=True)
                return True
            print("enable_app", app,
                  "legacy-settings unverified; falling through",
                  flush=True)
    except Exception as e:
        print("enable_app legacy-settings error", app, e, flush=True)
    # occ last resort (runner host only; no-op failure locally).
    try:
        port = urllib.parse.urlparse(c.base).port
    except Exception:
        port = None
    if port:
        occ(port, "app:install", app)
        occ(port, "app:enable", app)
        if verify_app(c, app, attempts=3):
            print("enable_app", app, "via occ (verified)", flush=True)
            return True
        print("enable_app", app, "occ unverified", flush=True)
    print("enable_app FAILED", app,
          "(no route verified enabled; appstore unreachable or "
          "app incompatible; seed gate)", flush=True)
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
    if apk and not os.path.exists(apk): apk = ""  # workflow sets env always
    if not apk:
        print("COMPANION GATE: COMPANION_APK not set; Deck SSO sign-in may fail",
              flush=True)
        return False
    install_discover(apk, tag + "-companion", pkg)
    launch(pkg, tag + "-companion")
    setup_server_login(tag + "-companion", f"http://10.0.2.2:{port}")
    time.sleep(4); dump(tag + "-companion-ready")
    return True

def deck_choose_account(tag, port):
    """Deck 'Choose account' SSO flow (round5 deck-1720 51284003318 /
    deck-1887 51284035421: arm went straight to the board tap while
    still on 'Welcome to Nextcloud Deck' + Choose account
    (id/add_button); COMPANION_APK was also unset in the workflow,
    so no Files account existed to pick).

    Walk the flow screen by screen, dumping each: Choose account ->
    pick the companion account row (parity / 10.0.2.2) if present,
    else Add account -> server URL field if shown -> browser SSO
    user/pass -> Log in -> Grant access. Stops when the welcome /
    choose-account screen is gone. Raises a named gate (with UI)
    if it cannot get past sign-in, instead of a board tap miss."""
    app_url = f"http://10.0.2.2:{port}"
    for step in range(14):
        r = dump(f"{tag}-deck-sso{step}")
        r = dismiss_dialogs(r, tag)
        t = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        print("DECK SSO", step, texts(r), flush=True)
        if "Keep your data secure" in t or "Sign up with provider" in t:
            raise RuntimeError(f"deck SSO gate: companion Files not signed in ui={texts(r)}")
        if "Welcome to Nextcloud Deck" not in t \
                and "Choose account" not in t and "Choose an account" not in t \
                and "@10.0.2.2" not in t \
                and not find(r, rid="add_button"):
            # Past sign-in (board list / empty state / syncing).
            if step == 0:
                print("deck: already signed in, no Choose account",
                      flush=True)
            time.sleep(3); dump(tag + "-deck-ready")
            return True
        # 0) Account picker dialog with OK (deck-204/notes 51304615111)
        if exact_nodes(r, "OK") and any("@" in (n.get("text") or "") for n in nodes(r)):
            for n in nodes(r):
                if "@" in (n.get("text") or ""):
                    tap_node(n); time.sleep(1); break
            try_tap([], ["OK"], tag+"-choose-ok"); time.sleep(4); continue
        if exact_nodes(r, "Allow"):
            try_tap([], ["Allow"], tag+"-allow"); time.sleep(4); continue
        # 1) Welcome screen button.
        if find(r, rid="add_button") or exact_nodes(r, "Choose account"):
            tap_any(["add_button"], ["Choose account"],
                    tag + "-choose-account")
            time.sleep(3); continue
        # 2) Account picker: companion account row.
        picked = False
        for lab in (USER, "parity", app_url, "10.0.2.2"):
            hit = [n for n in nodes(r)
                   if lab.lower() in ((n.get("text") or "") + " " +
                                      (n.get("content-desc") or "")).lower()
                   and "choose" not in (n.get("text") or "").lower()]
            if hit:
                print("deck: picking account row", lab, flush=True)
                tap_node(hit[0]); time.sleep(4); picked = True; break
        if picked:
            continue
        # 3) Server URL field (direct login variant).
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits and any(k in t.lower() for k in
                         ("server", "url", "address", "nextcloud")) \
                and "password" not in t.lower():
            try:
                set_field(["server", "url", "host", "address"],
                          ["Server address", "Server URL", "Server",
                           "URL", "Address"], app_url, tag + "-deck-server")
                hide_kb()
                try_tap([], ["Next", "Connect", "Continue", "Log in",
                             "Login"], tag + "-deck-server-next")
                time.sleep(5); continue
            except Exception as e:
                print("deck server field miss", e, flush=True)
        # 4) Browser SSO credentials.
        if "password" in t.lower() and edits:
            try:
                set_field(["username", "user", "email"],
                          ["Username", "User name", "Email"],
                          USER, tag + "-deck-user")
            except Exception as e:
                print("deck user field miss", e, flush=True)
            set_field(["password"], ["Password"], PASS, tag + "-deck-pass")
            hide_kb()
            tap_any(["login"], ["Log in", "Login", "Sign in"],
                    tag + "-deck-login")
            time.sleep(5); continue
        # 5) Add-account / grant / continue buttons.
        acted = False
        for lab in ("Add account", "Grant access", "Allow",
                    "Continue", "Log in", "Login", "OK"):
            if exact_nodes(r, lab):
                print("deck: tapping", lab, flush=True)
                try_tap([], [lab], tag + "-deck-" + lab.lower().replace(" ", "-"))
                time.sleep(4); acted = True; break
        if acted:
            continue
        raise RuntimeError(
            f"deck SSO gate: stuck at step {step} (companion account "
            f"missing? COMPANION_APK={'set' if os.environ.get('COMPANION_APK') else 'UNSET'}) "
            f"ui={texts(r)}")
    r = dump(tag + "-deck-sso-timeout")
    raise RuntimeError(f"deck SSO gate: still on sign-in after walk "
                       f"ui={texts(r)}")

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

def cal_path(user, name):
    return f"/remote.php/dav/calendars/{user}/{name}/"

def mkcalendar(c, user, name, display=None, components="VEVENT"):
    """MKCALENDAR (etar-1904 explore 51286878316 died at import: this and
    all_ics/delete_matching/ics_field were referenced by etar/opentasks-923/
    tasks-719 but never defined). 201 created / 405 already exists = ok."""
    body = (b'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
            b'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
            b"<d:displayname>" + (display or name).encode() + b"</d:displayname>"
            b"<c:supported-calendar-component-set>"
            b'<c:comp name="' + components.encode() + b'"/>'
            b"</c:supported-calendar-component-set>"
            b"</d:prop></d:set></c:mkcalendar>")
    code, txt = dav(c, "MKCALENDAR", cal_path(user, name), body)
    print("mkcalendar", name, code, str(txt)[:200], flush=True)
    if code not in (200, 201, 204, 405):
        raise RuntimeError(f"mkcalendar gate: {name} HTTP {code} {str(txt)[:300]}")
    return code

def all_ics(c, user, calendars):
    """Yield (calendar, href, ics_text) for every .ics in calendars."""
    for cal in calendars:
        code, txt = dav(c, "PROPFIND", cal_path(user, cal), depth=1,
                        body=b'<?xml version="1.0"?>'
                             b'<d:propfind xmlns:d="DAV:"><d:prop>'
                             b"<d:getetag/></d:prop></d:propfind>")
        print("all_ics propfind", cal, code, flush=True)
        for h in hrefs(txt):
            if h.endswith(".ics"):
                code2, ics = c.req("GET", h)
                if code2 == 200:
                    yield cal, h, ics

def delete_matching(c, user, calendars, needle):
    n = 0
    for cal, h, ics in list(all_ics(c, user, calendars)):
        if needle in ics:
            print("delete_matching", h, c.req("DELETE", h)[0], flush=True)
            n += 1
    return n

def ics_field(txt, field):
    m = re.search(rf"^{re.escape(field)}[^:\r\n]*:([^\r\n]+)", txt or "", re.M)
    return m.group(1).strip() if m else None

def put_ics(c, user, cal, uid, ics):
    code, txt = c.req("PUT", cal_path(user, cal) + uid + ".ics",
                      ics.encode(), {"Content-Type": "text/calendar"})
    print("put_ics", cal, uid, code, str(txt)[:200], flush=True)
    if code not in (200, 201, 204):
        raise RuntimeError(f"put_ics gate: {cal}/{uid} HTTP {code} {str(txt)[:300]}")
    return code

def occ(port, *args):
    """Run occ in the Nextcloud container publishing `port` (runner host).
    For trusted_domains + app install/enable where OCS appstore fails
    (deck-204/notes NC17/20, talk-4248 HTTP400). Returns (code, out)."""
    import subprocess
    try:
        ps = subprocess.run(["docker", "ps", "--filter", f"publish={port}",
                             "--format", "{{.Names}}"],
                            capture_output=True, text=True, timeout=30)
        names = [n for n in ps.stdout.split() if n]
        print("occ containers", port, names, flush=True)
        if not names:
            return 1, "no container"
        r = subprocess.run(["docker", "exec", "-u", "www-data", names[0],
                            "php", "occ", *args],
                           capture_output=True, text=True, timeout=180)
        out = (r.stdout + r.stderr)[-800:]
        print("occ", args, r.returncode, out, flush=True)
        return r.returncode, out
    except Exception as e:
        print("occ error", args, e, flush=True)
        return 1, str(e)

def ensure_trusted_and_app(port, app=None):
    occ(port, "config:system:set", "trusted_domains", "2", "--value=10.0.2.2")
    occ(port, "config:system:set", "trusted_domains", "3", "--value=127.0.0.1")
    if app:
        occ(port, "app:install", app)
        occ(port, "app:enable", app)
        occ(port, "app:list")
