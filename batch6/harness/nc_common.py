"""Nextcloud helpers for batch6 (LOCAL PREP ONLY, not run, NOT PROVEN).
Made-up accounts only; credentials from common.py env/defaults, never printed
beyond the made-up default already in common.py."""
import os, time, base64, urllib.parse, re
from common import *  # noqa: F401,F403
from api import Client, wait_health

def nc_client(port, user=None):
    c = Client(f"http://127.0.0.1:{port}")
    wait_health(c, "/status.php", want=(200,))
    c.headers["Authorization"] = "Basic " + base64.b64encode(
        f"{user or USER}:{PASS}".encode()).decode()
    c.headers["OCS-APIRequest"] = "true"
    return c

def ensure_user(c, userid):
    code, _ = c.json("POST", "/ocs/v1.php/cloud/users?format=json",
                     {"userid": userid, "password": PASS}, form=True)
    print("ensure_user", userid, code, flush=True)

def enable_app(c, app):
    for path in [f"/ocs/v2.php/apps/appstore/api/v1/apps/{app}?format=json",
                 f"/ocs/v1.php/cloud/apps/{app}?format=json"]:
        code, _ = c.json("POST", path, {}, form=True)
        print("enable_app", app, path, code, flush=True)
        if code in (200, 201):
            return code
    print("enable_app FAILED (explore gate: install via occ/appstore)", app, flush=True)
    return 0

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

def mkcalendar(c, user, name, display, components="VEVENT"):
    path = f"/remote.php/dav/calendars/{user}/{name}/"
    body = (f'<?xml version="1.0"?><c:mkcalendar xmlns:d="DAV:" '
            f'xmlns:c="urn:ietf:params:xml:ns:caldav"><d:set><d:prop>'
            f'<d:displayname>{display}</d:displayname>'
            f'<c:supported-calendar-component-set>'
            f'<c:comp name="{components}"/></c:supported-calendar-component-set>'
            f'</d:prop></d:set></c:mkcalendar>').encode()
    print("mkcalendar", name, dav(c, "MKCALENDAR", path, body)[0], flush=True)
    return path

def ics_hrefs(c, cal_path):
    code, txt = dav(c, "PROPFIND", cal_path,
                    b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:">'
                    b'<d:prop><d:getetag/></d:prop></d:propfind>', depth=1)
    return sorted(set(h for h in hrefs(txt) if h.endswith(".ics")))

def all_ics(c, user, cal_names):
    """[(cal_name, href, text)] for every .ics in named calendars."""
    out = []
    for name in cal_names:
        for href in ics_hrefs(c, f"/remote.php/dav/calendars/{user}/{name}/"):
            code, txt = c.req("GET", href)
            if code == 200:
                out.append((name, href, txt.replace("\r\n ", "").replace("\r\n\t", "")))
    return out

def delete_matching(c, user, cal_names, needle):
    for name, href, txt in all_ics(c, user, cal_names):
        if needle in txt:
            print("delete prior", href, c.req("DELETE", href)[0], flush=True)

def ics_field(txt, field):
    m = re.search(rf"^{field}[^:]*:(.+)$", txt, re.M)
    return m.group(1).strip() if m else None
