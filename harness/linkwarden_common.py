"""linkwarden-1621 shared seed/API/app helpers.

Bug: sharing B from Chrome first creates a duplicate of previously saved A;
second share creates proper B. Fix candidate 1.4.6 f64c8bea: Android
recreates MainActivity with the original share intent after process kill,
so a restored share must be ignored. Deterministic route explored here:
share A (task's original intent) -> Home -> `am kill` (process death, task
kept, as Android background kill) -> share B from Chrome.
Made-up accounts only; session token in memory, never printed.
"""
import json, os, re, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT, PKG = 10100, "app.linkwarden"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
URL_A = "https://example.com/parity-linkwarden-1621-a"
URL_B = "https://example.com/parity-linkwarden-1621-b"
NAME, COLLECTION, TAG, DESC = ("Parity Linkwarden 1621", "Reading Parity",
                               "Nature", "Share target check")
PASS_LW = "parity-madeup-pass-123"
CUR = {}  # current arm seed {user, token, collection_id}


def http(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw, code = r.read().decode("utf-8", "ignore"), r.status
    except urllib.error.HTTPError as e:
        raw, code = e.read().decode("utf-8", "ignore"), e.code
    except Exception as e:
        print("http", method, path, "ERR", e, flush=True)
        return 0, {}
    try:
        out = json.loads(raw)
    except Exception:
        out = {"raw": raw[:300]}
    # Never print bodies that may carry a session token.
    safe = {k: (sorted(v.keys()) if isinstance(v, dict) else type(v).__name__)
            for k, v in out.items()} if isinstance(out, dict) else type(out).__name__
    print("http", method, path, code, safe, flush=True)
    return code, out


def wait_server(timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        code, _ = http("GET", "/api/v1/config")
        if code == 200:
            return
        time.sleep(5)
    raise RuntimeError("linkwarden server not healthy")


def _find_token(obj):
    if isinstance(obj, dict):
        for k in ("session", "token", "accessToken"):
            v = obj.get(k)
            if isinstance(v, str) and len(v) > 10:
                return v
        for v in obj.values():
            t = _find_token(v)
            if t:
                return t
    return None


def seed(tag, seed_a=False):
    """Fresh made-up user per arm + collection + tag. Optionally seed A via
    API (website arm; app arms share A in-app as the reporter did)."""
    wait_server()
    suffix = re.sub(r"[^a-z0-9]", "", tag.lower()) + str(int(time.time()) % 100000)
    user = "parity1621" + suffix
    code, _ = http("POST", "/api/v1/users",
                   {"name": "Parity", "username": user,
                    "email": user + "@example.invalid", "password": PASS_LW})
    if code not in (200, 201):
        raise RuntimeError(f"create user failed {code}")
    code, out = http("POST", "/api/v1/session",
                     {"username": user, "password": PASS_LW,
                      "sessionName": "Parity prove"})
    token = _find_token(out)
    if not token:
        raise RuntimeError(f"session token missing code={code}")
    code, out = http("POST", "/api/v1/collections", {"name": COLLECTION}, token)
    coll = (out.get("response") or {}) if isinstance(out, dict) else {}
    def tag_names_now():
        _, o = http("GET", "/api/v1/tags", token=token)
        data = o.get("data") if isinstance(o, dict) else None
        tags = data.get("tags") if isinstance(data, dict) else \
            (o.get("response") if isinstance(o, dict) else None)
        return [t.get("name") for t in tags] if isinstance(tags, list) else []
    # POST /tags shape rejected in website run 51716721693 (400); seed the
    # existing tag via a dummy link carrying it, then delete the dummy.
    if TAG not in tag_names_now():
        code, out = http("POST", "/api/v1/links",
                         {"url": "https://example.com/parity-linkwarden-1621-seedtag",
                          "name": "seed tag", "tags": [{"name": TAG}]}, token)
        dummy = (out.get("response") or {}) if isinstance(out, dict) else {}
        print("seed tag via dummy link", code, dummy.get("id"), flush=True)
        if dummy.get("id"):
            http("DELETE", "/api/v1/links", {"linkIds": [dummy["id"]]}, token)
    tag_names = tag_names_now()
    if TAG not in tag_names:
        raise RuntimeError(f"seed tag {TAG} missing, tags={tag_names}")
    print("seed", tag, "user", user, "collection", coll.get("id"),
          "tags", tag_names, flush=True)
    CUR.clear()
    CUR.update({"user": user, "token": token, "collection_id": coll.get("id")})
    if seed_a:
        code, out = http("POST", "/api/v1/links",
                         {"url": URL_A, "name": "Parity A previously saved"},
                         token)
        print("seed A via API", code, flush=True)
    return dict(CUR)


def links(token=None):
    token = token or CUR["token"]
    rows, cursor = [], None
    for _ in range(6):
        path = "/api/v1/links?sort=0" + (f"&cursor={cursor}" if cursor else "")
        code, out = http("GET", path, token=token)
        resp = out.get("response") if isinstance(out, dict) else None
        page = resp if isinstance(resp, list) else \
            (resp.get("links") if isinstance(resp, dict) else [])
        if not page:
            break
        rows += page
        nxt = resp.get("nextCursor") if isinstance(resp, dict) else None
        if not nxt:
            break
        cursor = nxt
    return rows


def summarize(rows):
    a = [r for r in rows if r.get("url") == URL_A]
    b = [r for r in rows if r.get("url") == URL_B]
    org = next((r for r in b if r.get("name") == NAME), b[0] if b else None)
    return {"A_count": len(a), "B_count": len(b),
            "B_name": org.get("name") if org else None,
            "B_collection": (org.get("collection") or {}).get("name") if org else None,
            "B_tags": sorted(t.get("name") for t in (org.get("tags") or [])) if org else None,
            "B_description": org.get("description") if org else None}


def get():
    rows = links()
    print("links raw", [(r.get("id"), r.get("url"), r.get("name"),
                         (r.get("collection") or {}).get("name"),
                         [t.get("name") for t in (r.get("tags") or [])],
                         r.get("description")) for r in rows], flush=True)
    return summarize(rows)


def wait_counts(tag, pred, timeout=40):
    """Poll API until pred(summary) or timeout; return last summary."""
    t0, last = time.time(), None
    while time.time() - t0 < timeout:
        last = summarize(links())
        print("counts", tag, last, flush=True)
        if pred(last):
            return last
        time.sleep(3)
    print("counts timeout", tag, last, flush=True)
    return last


# ---- app UI ----

def login_app(tag, user):
    launch(PKG, tag)
    # server picker -> Self-hosted -> URL -> Set (upstream Maestro login flow)
    tap_any(["server-picker"], ["Hosted on:", "cloud.linkwarden.app"],
            tag + "-server-picker")
    time.sleep(2); dump(tag + "-server-menu")
    tap_any([], ["Self-hosted"], tag + "-self-hosted")
    time.sleep(2)
    set_field(["self-hosted-server-url"], ["https://example.com"], APP_URL,
              tag + "-server-url")
    hide_kb()
    tap_any(["self-hosted-server-submit"], ["Set"], tag + "-server-set")
    time.sleep(3); dump(tag + "-server-set-done")
    tap_any([], ["Login"], tag + "-login-open")
    time.sleep(2)
    set_field(["login-username"], ["Email or Username"], user, tag + "-user")
    hide_kb()
    set_field(["login-password"], ["Password"], PASS_LW, tag + "-pass")
    hide_kb()
    tap_any(["login-submit"], ["Login"], tag + "-login-submit")
    for i in range(15):
        time.sleep(2)
        r = dump(tag + f"-login-wait{i}")
        print("LOGIN WAIT UI", texts(r), flush=True)
        if find(r, substr="Dashboard"):
            return
        dismiss_dialogs(r, tag)
    raise RuntimeError("login did not reach Dashboard ui=" + str(texts(r)))


def open_chrome(url, tag):
    adb("shell", "am", "start", "-a", "android.intent.action.VIEW",
        "-d", url, "-p", "com.android.chrome")
    time.sleep(4)
    r = dump(tag + "-chrome")
    print("CHROME UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)  # Chrome first-run: Accept & continue etc.
    time.sleep(2)
    r = dump(tag + "-chrome2")
    print("CHROME2 UI", texts(r), flush=True)
    if not find(r, rid="menu_button"):
        # FRE may need a second pass / page still loading
        r = dismiss_dialogs(r, tag)
        time.sleep(3)
        r = dump(tag + "-chrome3")
        print("CHROME3 UI", texts(r), flush=True)
    return r


def share_from_chrome(url, tag):
    open_chrome(url, tag)
    tap_any(["menu_button"], [], tag + "-chrome-menu")
    time.sleep(2); dump(tag + "-chrome-menu-open")
    tap_any(["share_menu_id"], ["Share"], tag + "-chrome-share")
    time.sleep(3)
    r = dump(tag + "-share-sheet")
    print("SHARE SHEET UI", texts(r), flush=True)
    tap_any([], ["Linkwarden"], tag + "-share-linkwarden")
    # incoming screen: One sec... -> Link Saved! -> dashboard (1.5s)
    for i in range(12):
        time.sleep(2)
        r = dump(tag + f"-incoming{i}")
        print("INCOMING UI", i, texts(r), flush=True)
        t = " ".join((n.get("text") or "") for n in nodes(r))
        if "Link Saved" in t or "Dashboard" in t:
            break
        if "Error" in t:
            break
    dump(tag + "-after-save")


def share_via_chooser(url, tag):
    """Second route: system share sheet (as from any app) instead of
    Chrome's menu. SEND text/plain chooser -> tap Linkwarden."""
    adb("shell", "am", "start", "-a", "android.intent.action.SEND",
        "-t", "text/plain", "--es", "android.intent.extra.TEXT", url)
    time.sleep(3)
    r = dump(tag + "-chooser")
    print("CHOOSER UI", texts(r), flush=True)
    tap_any([], ["Linkwarden"], tag + "-chooser-linkwarden")
    time.sleep(1.5)
    # Resolver shows Just once / Always after selecting (explore
    # 51719200222 chooser UI); delivery needs Just once.
    r = dump(tag + "-chooser-selected")
    print("CHOOSER SELECTED UI", texts(r), flush=True)
    if find(r, substr="Just once"):
        tap_any([], ["Just once"], tag + "-chooser-just-once")
    for i in range(12):
        time.sleep(2)
        r = dump(tag + f"-incoming{i}")
        print("INCOMING UI", i, texts(r), flush=True)
        t = " ".join((n.get("text") or "") for n in nodes(r))
        if "Link Saved" in t or "Dashboard" in t or "Error" in t:
            break
    dump(tag + "-after-save")


def home_and_kill(tag):
    adb("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(2)
    print("pid before kill", adb("shell", "pidof", PKG).stdout.strip(), flush=True)
    r = adb("shell", "am", "kill", PKG)
    print("am kill", r.stdout, r.stderr, flush=True)
    time.sleep(2)
    print("pid after kill", adb("shell", "pidof", PKG).stdout.strip(), flush=True)
    dump(tag + "-killed")


def organise_b(tag):
    """Links tab -> long-press B row -> Edit Link -> name/collection/tag/
    description -> Save. Every screen dumped (explore evidence)."""
    time.sleep(2)
    r = dump(tag + "-organise0")
    print("ORGANISE0 UI", texts(r), flush=True)
    # bottom-nav Links (lowest Links label; dashboard stats also say Links)
    cands = [n for n in nodes(r)
             if (n.get("text") or "").strip() == "Links"
             or (n.get("content-desc") or "").strip() == "Links"]
    if cands:
        cands.sort(key=lambda n: center(n)[1], reverse=True)
        print("tap Links tab", cands[0].get("bounds"), flush=True)
        tap_node(cands[0]); time.sleep(3)
    else:
        tap_any([], ["Links"], tag + "-links-tab"); time.sleep(3)
    r = dump(tag + "-links-list")
    print("LINKS LIST UI", texts(r), flush=True)
    # B row: node mentioning B slug/host, else newest (topmost) row text
    brow = [n for n in nodes(r)
            if "parity-linkwarden-1621-b" in ((n.get("text") or "") +
                                              (n.get("content-desc") or ""))]
    if not brow:
        brow = [n for n in nodes(r)
                if "example.com" in ((n.get("text") or "") +
                                     (n.get("content-desc") or ""))]
    if not brow:
        raise RuntimeError("B row not found ui=" + str(texts(r)))
    brow.sort(key=lambda n: center(n)[1])
    x, y = center(brow[0])
    print("long-press B row at", x, y, brow[0].get("text"), flush=True)
    adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
    time.sleep(2)
    r = dump(tag + "-row-menu")
    print("ROW MENU UI", texts(r), flush=True)
    tap_any([], ["Edit Link"], tag + "-edit-link")
    time.sleep(2)
    r = dump(tag + "-edit-sheet")
    print("EDIT SHEET UI", texts(r), flush=True)
    # Name = first EditText
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if not edits:
        raise RuntimeError("edit sheet no fields ui=" + str(texts(r)))
    tap_node(edits[0]); time.sleep(0.8); clear_field(); type_value(NAME)
    hide_kb(); dump(tag + "-name-typed")
    # Collection row shows current collection name
    tap_any([], ["Unorganized"], tag + "-collection-row")
    time.sleep(2); dump(tag + "-collections")
    tap_any([], [COLLECTION], tag + "-pick-collection")
    time.sleep(2); dump(tag + "-collection-picked")
    # Tags row
    tap_any([], ["No tags"], tag + "-tags-row")
    time.sleep(2); dump(tag + "-tags")
    tap_any([], [TAG], tag + "-pick-tag")
    time.sleep(1.5); dump(tag + "-tag-picked")
    tap_any([], ["Back"], tag + "-tags-back")
    time.sleep(2)
    r = dump(tag + "-edit-back")
    print("EDIT BACK UI", texts(r), flush=True)
    # Description = last EditText
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    tap_node(edits[-1]); time.sleep(0.8); clear_field(); type_value(DESC)
    hide_kb()
    dump(tag + "-before-save")
    tap_any([], ["Save"], tag + "-save")
    time.sleep(4)
    dump(tag + "-after-save")
