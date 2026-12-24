#!/usr/bin/env python3
"""nextcloud-16039 prove harness (LOCAL PREP ONLY, not run).
Bug: Nextcloud Android 3.34.1 editing a link share re-sends total download
limit (5), resetting count; remaining jumps 3->5. Fixed 3.35.0 + web keep
remaining=3. Check: OCS shares API label/hide_download + remaining extracted
from share attributes (limit/count field names captured+printed at seed;
pack PROVE GATE: if API exposes no limit/count, seed raises, do not prove
via UI only). Seed: folders Projects/2026/Clients + harbour-brief.pdf via
WebDAV, public link share label 'Harbour client copy', allow-editing, limit
5 via files_downloadlimit endpoints (variants tried+printed), 2 public
downloads -> count=2 remaining=3 verified before each arm.
Made-up admin parity / made-up pass (compose env defaults)."""
import os, sys, json, time, base64, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import ensure_trusted_and_app

PORT, PKG = 12202, "com.nextcloud.client"
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
PATH = "/Projects/2026/Clients/harbour-brief.pdf"
_auth = base64.b64encode(f"{USER}:{PASS}".encode()).decode()

def req(method, path, body=None, headers=None, raw=False):
    data = body if isinstance(body, bytes) else \
        urllib.parse.urlencode(body).encode() if isinstance(body, dict) else None
    r = urllib.request.Request(BASE + path, method=method, data=data, headers={
        "Authorization": "Basic " + _auth, "OCS-APIRequest": "true",
        **({"Content-Type": "application/x-www-form-urlencoded"} if isinstance(body, dict) else {}),
        **(headers or {})})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            b = resp.read()
            return resp.status, b if raw else b.decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        b = e.read()
        return e.code, b if raw else b.decode("utf-8", "ignore")

def ocs(method, path, body=None):
    sep = "&" if "?" in path else "?"
    code, txt = req(method, path + sep + "format=json", body)
    try: d = json.loads(txt)
    except Exception: d = txt[:800]
    print("ocs", method, path, code, json.dumps(d)[:1600], flush=True)
    return code, d

def wait_server(timeout=240):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            code, txt = req("GET", "/status.php")
            print("status.php", code, txt[:300], flush=True)
            if code == 200 and '"installed":true' in txt.replace(" ", ""):
                # capabilities: files_downloadlimit gate
                ocs("GET", "/ocs/v2.php/cloud/capabilities")
                return
        except Exception as e:
            print("wait server", e, flush=True)
        time.sleep(5)
    raise RuntimeError("nextcloud not installed in time")

def shares():
    code, d = ocs("GET", "/ocs/v2.php/apps/files_sharing/api/v1/shares?path=" +
                  urllib.parse.quote(PATH))
    rows = ((d.get("ocs") or {}).get("data") or []) if isinstance(d, dict) else []
    return rows if isinstance(rows, list) else [rows]

def remaining_of(share):
    """Search share + attributes recursively for limit/count/remaining."""
    found = {}
    # attributes may be a JSON string (51301586483)
    if isinstance(share.get("attributes"), str):
        try: share = {**share, "attributes": json.loads(share["attributes"])}
        except Exception: pass
    def walk(o, prefix=""):
        if isinstance(o, dict):
            for k, v in o.items():
                lk = k.lower()
                if any(s in lk for s in ("downloadlimit", "download_limit", "limit", "count", "remaining")) \
                        and isinstance(v, (int, float, str)):
                    found[prefix + k] = v
                walk(v, prefix + k + ".")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{prefix}{i}.")
    walk(share)
    # attributes: [{scope:downloadlimit,key:limit|count,value:N}]
    attrs = share.get("attributes")
    if isinstance(attrs, list):
        for a in attrs:
            if isinstance(a, dict) and a.get("scope") == "downloadlimit":
                found["attr." + str(a.get("key"))] = a.get("value")
    print("limit-ish fields", found, "share keys", sorted(share.keys()), flush=True)
    print("share attributes raw", json.dumps(share.get("attributes"))[:1600], flush=True)
    # Prefer explicit remaining, else limit-count pairs.
    for k, v in found.items():
        if "remaining" in k.lower():
            try: return int(v), found
            except Exception: pass
    limit = count = None
    for k, v in found.items():
        lk = k.lower()
        try: iv = int(v)
        except Exception: continue
        if "limit" in lk and "count" not in lk: limit = iv
        if "count" in lk: count = iv
    if limit is not None:
        return limit - (count or 0), found
    return None, found

def get():
    rows = shares()
    links = [s for s in rows if str(s.get("share_type")) == "3" or s.get("url")]
    print("link shares", len(links), flush=True)
    if not links:
        return {"label": None, "remaining": None, "hide_download": None}
    s = links[0]
    rem, _ = remaining_of(s)
    if rem is None and s.get("token"):
        # Token endpoint is source of truth (51483056701: attrs empty)
        code, d = ocs("GET", f"/ocs/v2.php/apps/files_downloadlimit/api/v1/{s['token']}/limit")
        print("downloadlimit GET", code, str(d)[:600], flush=True)
        data = ((d.get("ocs") or {}).get("data") or {}) if isinstance(d, dict) else {}
        if isinstance(data, dict):
            lim, cnt = data.get("limit"), data.get("count")
            if lim is not None:
                rem = int(lim) - int(cnt or 0)
    return {"label": s.get("label"), "remaining": rem,
            "hide_download": bool(s.get("hide_download")) if s.get("hide_download") is not None else None}

def seed():
    ensure_trusted_and_app(PORT, "files_downloadlimit")
    wait_server()
    for path in ["/ocs/v2.php/apps/appstore/api/v1/apps/enable",
                 "/ocs/v1.php/cloud/apps/files_downloadlimit"]:
        code, d = ocs("POST", path, {"appId": "files_downloadlimit", "groups": []} if "appstore" in path else {})
        print("enable files_downloadlimit", path, code, flush=True)
    # WebDAV folders + file (409/405 = already exists, fine).
    for d in ["/Projects", "/Projects/2026", "/Projects/2026/Clients"]:
        print("mkcol", d, req("MKCOL", f"/remote.php/dav/files/{USER}" + d)[0], flush=True)
    pdf = b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"
    print("put pdf", req("PUT", f"/remote.php/dav/files/{USER}" + PATH, pdf,
                         {"Content-Type": "application/pdf"})[0], flush=True)
    # Delete prior link shares, recreate seeded state.
    for s in shares():
        if s.get("id"):
            ocs("DELETE", f"/ocs/v2.php/apps/files_sharing/api/v1/shares/{s['id']}")
    code, d = ocs("POST", "/ocs/v2.php/apps/files_sharing/api/v1/shares",
                  {"path": PATH, "shareType": 3, "permissions": 15,
                   "label": "Harbour client copy"})
    share = ((d.get("ocs") or {}).get("data") or {}) if isinstance(d, dict) else {}
    sid, token = share.get("id"), share.get("token")
    print("created share id/token present", sid, bool(token), flush=True)
    if not sid:
        raise RuntimeError("share create failed (see OCS dump)")
    # Set download limit 5: files_downloadlimit variants (explore locks exact).
    limit_ok = False
    for method, path, body in [
        # App DELETEs /api/v1/<token>/limit (51479489325): set via token
        # endpoint so files_downloadlimit table + app prefill see it.
        ("PUT", f"/ocs/v2.php/apps/files_downloadlimit/api/v1/{token}/limit", {"limit": 5}),
        ("POST", f"/ocs/v2.php/apps/files_downloadlimit/api/v1/{token}/limit", {"limit": 5}),
        ("PUT", f"/ocs/v2.php/apps/files_downloadlimit/api/v1/limit/{sid}", {"limit": 5}),
        ("POST", "/ocs/v2.php/apps/files_downloadlimit/api/v1/limit",
         {"shareId": sid, "limit": 5}),
        ("PUT", f"/ocs/v2.php/apps/files_sharing/api/v1/shares/{sid}",
         {"attributes": json.dumps([{"scope": "downloadlimit", "key": "limit", "value": 5}, {"scope": "downloadlimit", "key": "count", "value": 2}])}),
        ("PUT", f"/ocs/v2.php/apps/files_sharing/api/v1/shares/{sid}",
         {"downloadLimit": 5}),
    ]:
        code, d = ocs(method, path, body)
        if code in (200, 201, 204):
            limit_ok = True; print("limit set via", method, path, flush=True); break
    rows = shares()
    if rows:
        rem, found = remaining_of(rows[0])
        print("after limit-set remaining", rem, found, flush=True)
        if rem is None:
            print("limit/count attrs not yet exposed pre-download; "
                  "final seed gate will judge", flush=True)
    if not limit_ok:
        print("WARNING no limit endpoint succeeded; remaining check will judge", flush=True)
    # Two public downloads -> count=2, remaining=3.
    if token:
        for i in range(1):  # each GET counts twice (51483811662 count=4)
            code, body = req("GET", f"/s/{token}/download", raw=True)
            print("public download", i, code, len(body), flush=True)
            time.sleep(1)
    g = get()
    print("seeded state (expect remaining=3)", g, flush=True)
    if g["remaining"] != 3:
        raise RuntimeError(f"seed gate: remaining={g['remaining']} != 3; "
                           "limit/count seeding not deterministic (explore lock)")
    return g

def setup_account(tag):
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    if try_tap([], ["Log in", "Login", "Sign in"], tag + "-login-entry"):
        time.sleep(2)
    set_field(["server", "url", "host"], ["Server address", "Server", "URL", "Host"],
              APP_URL, tag + "-server")
    tap_any([], ["Log in", "Login", "Connect", "Next"], tag + "-connect")
    time.sleep(5); dump(tag + "-login-page")
    # Web-login flow inside app or native fields: try both label sets.
    try:
        set_field(["username", "user"], ["Username", "User name", "User"], USER, tag + "-user")
        set_field(["password"], ["Password"], PASS, tag + "-pass")
        back()
        tap_any([], ["Log in", "Login", "Sign in", "Grant access"], tag + "-submit")
    except Exception as e:
        print("native login fields miss (webview flow?)", e, flush=True)
        dump(tag + "-login-stuck")
        raise
    time.sleep(6)
    # Grant-access / account confirmation screens.
    for lab in ["Grant access", "Allow", "Continue"]:
        if try_tap([], [lab], tag + f"-{lab}"):
            time.sleep(3)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)

def do_task(tag, second=False):
    for _i in range(6):
        r = dump(tag+"-pre-task")
        if exact_nodes(r, "Storage permissions"):
            # dialog buttons at bottom; tap rightmost (51507675396 fixed-1)
            if not try_tap([], ["Allow all files", "Allow", "Grant", "OK"], tag+"-storage-allow"):
                adb("shell","input","tap","800","1298")
            time.sleep(2); continue
        if exact_nodes(r, "Don't allow"):
            try_tap([], ["Don't allow"], tag+"-notif-deny"); time.sleep(2); continue
        break
    for folder in ["Projects", "2026", "Clients"]:
        tap_any([], [folder], tag + f"-folder-{folder}")
        time.sleep(2); dump(tag + f"-in-{folder}")
    r = dump(tag + "-file-probe"); print("FILE UI", texts(r), flush=True)
    rows = [n for n in nodes(r) if "harbour-brief" in n.get("text", "").lower()]
    done = False
    if rows:
        ly = center(rows[0])[1]
        icons = [n for n in nodes(r) if any(k in (n.get("content-desc", "") + n.get("resource-id", "")).lower()
                 for k in ("more", "overflow", "menu", "share"))
                 and abs(center(n)[1] - ly) < 140]
        if icons:
            tap_node(icons[-1]); done = True
    if not done:
        long_press_text("harbour-brief.pdf", tag + "-longpress")
    time.sleep(1.5); dump(tag + "-file-menu")
    if not try_tap([], ["Details", "Share"], tag + "-share"):
        pass
    time.sleep(2); r = dump(tag + "-sharing"); print("SHARING UI", texts(r), flush=True)
    if exact_nodes(r, "Sharing"):
        try_tap([], ["Sharing"], tag+"-sharing-tab"); time.sleep(2); dump(tag+"-sharing2")
    # Edit existing public link: 51435885955 sharing tab shows
    # "Share link (Harbour client copy)" row with its own More menu
    # (overflow_menu at row y) below the file-header overflow.
    r = dump(tag + "-share-row-probe"); print("SHARE ROW UI", texts(r), flush=True)
    overs = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("overflow_menu")]
    if overs:
        tap_node(overs[-1]); time.sleep(2)
        r = dump(tag + "-share-menu"); print("SHARE MENU UI", texts(r), flush=True)
        # 51449225681: share menu = Settings/Send new email/Send link/Delete
        if not try_tap(["edit"], ["Settings", "Edit link", "Edit share", "Edit", "Customize link", "Link settings"], tag + "-edit-link"):
            back(); time.sleep(1)
            tap_any([], ["Share link (Harbour client copy)"], tag + "-link-row")
    else:
        tap_any([], ["Share link (Harbour client copy)", "Harbour client copy"], tag + "-link-row")
    time.sleep(2); r = dump(tag + "-share-editor")
    print("SHARE EDITOR UI", texts(r), flush=True)
    def label_step():
        # set_field splice fails on prefilled label (51489825760: got '2').
        # Tap field, move to end, delete existing text, type fresh.
        r = dump(tag + "-label-probe")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")
                 and "Harbour" in (n.get("text") or "")]
        if not edits:
            edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if edits:
            tap_node(edits[0]); time.sleep(1)
            adb("shell", "input", "keyevent", "123")  # MOVE_END
            for _ in range(30):
                adb("shell", "input", "keyevent", "67")  # DEL
            type_value("Harbour client copy v2"); time.sleep(1)
            dump(tag + "-label-typed")
        else:
            set_field(["label"], ["Label", "Share label"],
                      "Harbour client copy v2", tag + "-label")
    def toggles_step():
        dump(tag + "-dl-prefill")
        try: toggle_near("Hide download", True, tag + "-hide")
        except Exception as e: print("hide-download toggle miss", e, flush=True)
        if not try_tap([], ["View only", "View-only", "Can view"], tag + "-viewonly"):
            print("view-only option miss (explore lock)", flush=True)
            dump(tag + "-perm-probe")
    def expiry_step():
        try: toggle_near("Set expiration date", True, tag + "-expiry-on")
        except Exception as e: print("expiry toggle miss", e, flush=True)
        time.sleep(1); dump(tag + "-expiry")
        hide_kb(); time.sleep(1)
        # calendar icon row under expiry toggle; y varies with scroll
        # (51472555829: fixed 965 hit download-limit toggle)
        r = dump(tag + "-expiry-row")
        import re as _re
        def _cy(n):
            m = _re.findall(r"\d+", n.get("bounds") or "")
            return (int(m[1]) + int(m[3])) // 2 if len(m) == 4 else -1
        _exp = [n for n in nodes(r) if "expiration" in (n.get("text") or "")]
        _dl = [n for n in nodes(r) if "download limit" in (n.get("text") or "")]
        _y = (_cy(_exp[0]) + _cy(_dl[0])) // 2 if _exp and _dl else 845
        print("expiry calendar tap y", _y, flush=True)
        adb("shell", "input", "tap", "985", str(_y)); time.sleep(2)
        dump(tag + "-date-picker")
        try_tap([], ["Next month"], tag + "-next-month"); time.sleep(1.5)
        dump(tag + "-date-picker2")
        try_tap([], ["15"], tag + "-day15"); time.sleep(1)
        tap_any([], ["OK", "Done", "Set"], tag + "-date-ok"); time.sleep(2)
        dump(tag + "-expiry-set")
    # View only radio is at top; do it before scrolling (51462155437)
    if not try_tap([], ["View only"], tag + "-viewonly-first"):
        print("view-only first miss", flush=True)
    if second:  # alt order: toggles, expiry, label
        toggles_step(); expiry_step(); label_step()
    else:
        label_step(); expiry_step(); toggles_step()
    dump(tag + "-before-save")
    # NOTE: download-limit field deliberately untouched (bug step is save).
    hide_kb(); time.sleep(1)
    if not try_tap([], ["Share and copy link", "Apply", "Save"], tag + "-save"):
        swipe("up", tag + "-save-scroll"); time.sleep(1.5)
        tap_any([], ["Share and copy link", "Apply", "Save"], tag + "-save2")
    time.sleep(4); dump(tag + "-after-save")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk)
    # Chrome custom-tab session breaks 3rd login (buggy-3 x3): clear it
    adb("shell", "pm", "clear", "com.android.chrome")
    for perm in ["android.permission.READ_EXTERNAL_STORAGE","android.permission.WRITE_EXTERNAL_STORAGE","android.permission.READ_MEDIA_IMAGES","android.permission.READ_MEDIA_VIDEO","android.permission.POST_NOTIFICATIONS"]:
        adb("shell","pm","grant",PKG,perm)
    launch(PKG, tag)
    try:
        setup_server_login(tag, APP_URL)
    except Exception as e:
        # buggy-3 setup gate Chrome flake x2 (51492053021/51495311556)
        print("setup retry after", str(e)[:200], flush=True)
        adb("shell", "am", "force-stop", PKG); time.sleep(2)
        launch(PKG, tag + "-retry"); time.sleep(3)
        setup_server_login(tag + "-retry", APP_URL)
    time.sleep(5); dump(tag+"-ready"); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
