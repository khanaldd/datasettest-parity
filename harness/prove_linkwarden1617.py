#!/usr/bin/env python3
"""linkwarden-1617 prove. Bug: buggy app 1.2.1 cannot create a new tag
while editing a link (only 'No tags match'); fixed 1.2.3 adds
'Add tag "<name>"'. Goal: save URL, name 'Parity Linkwarden 1617',
collection 'Reading Parity', new tag 'Nature', description
'Tag creation check'. Wrong tags=[]; right tags=[Nature].
Seed per arm via API: register made-up account, session token (env/memory
only, never printed), collection 'Reading Parity', delete parity link +
'Nature' tag so buggy cannot select a pre-existing tag."""
import os, sys, time, json, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403

PORT, PKG = 10060, "app.linkwarden"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
LW_USER = os.environ.get("PARITY_LW_USER", "parity1617")
URL = "https://example.com/parity-linkwarden-1617"
NAME, COLL, TAG, DESC = "Parity Linkwarden 1617", "Reading Parity", "Nature", "Tag creation check"
_token = None

def _redact(obj):
    if isinstance(obj, dict):
        return {k: ("<redacted>" if any(s in k.lower() for s in
                ("token", "password", "secret")) else _redact(v))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [_redact(x) for x in obj]
    return obj

def req(method, path, body=None, auth=True):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"}
    if auth and _token:
        h["Authorization"] = "Bearer " + _token
    r = urllib.request.Request(BASE + path, method=method, data=data, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            txt, code = resp.read().decode("utf-8", "ignore"), resp.status
    except urllib.error.HTTPError as e:
        txt, code = e.read().decode("utf-8", "ignore"), e.code
    except Exception as e:
        print("http", method, path, "ERR", e, flush=True); return 0, None
    try:
        out = json.loads(txt)
    except Exception:
        out = txt
    print("http", method, path, code,
          json.dumps(_redact(out))[:900] if not isinstance(out, str)
          else out[:300], flush=True)
    return code, out

def _find_token(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in ("token", "accesstoken", "access_token") \
                    and isinstance(v, str) and len(v) > 10:
                return v
        for v in obj.values():
            t = _find_token(v)
            if t:
                return t
    if isinstance(obj, list):
        for v in obj:
            t = _find_token(v)
            if t:
                return t
    return None

def _items(out):
    """Normalize Linkwarden list payloads: {response:[...]} / [...] /
    {response:{links:[...]}} etc."""
    if isinstance(out, list):
        return out
    if isinstance(out, dict):
        for k in ("response", "links", "collections", "tags", "data"):
            v = out.get(k)
            if isinstance(v, list):
                return v
            if isinstance(v, dict):
                got = _items(v)
                if got:
                    return got
    return []

def ensure_token():
    global _token
    if _token:
        return _token
    # wait for server (migrations on first boot can take a while)
    for i in range(60):
        code, _ = req("GET", "/login", auth=False)
        if code in (200, 302, 307, 401, 403):
            break
        time.sleep(5)
    req("POST", "/api/v1/users",
        {"name": "Parity Tester", "username": LW_USER, "password": PASS},
        auth=False)
    code, out = req("POST", "/api/v1/session",
                    {"username": LW_USER, "password": PASS,
                     "sessionName": "parity-prove"}, auth=False)
    _token = _find_token(out)
    if not _token:
        raise RuntimeError(f"session token not found (code {code}); "
                           "see redacted response above")
    print("session token acquired (not printed)", flush=True)
    return _token

def list_links():
    for path in ("/api/v1/links", "/api/v1/search?searchQueryString=",
                 "/api/v1/dashboard"):
        code, out = req("GET", path)
        items = [x for x in _items(out) if isinstance(x, dict) and "url" in x]
        if code == 200 and (items or path == "/api/v1/links"):
            return items
    return []

def get():
    ensure_token()
    match = None
    for lnk in list_links():
        if URL in (lnk.get("url") or "") or lnk.get("name") == NAME:
            match = lnk
            break
    if not match:
        return {"missing": True, "name": None, "collection": None,
                "description": None, "url": None, "tags": []}
    code, out = req("GET", f"/api/v1/links/{match['id']}")
    detail = out.get("response") if isinstance(out, dict) else None
    if isinstance(detail, dict) and detail.get("id"):
        match = detail
    coll = match.get("collection") or {}
    tags = sorted(t.get("name") for t in (match.get("tags") or [])
                  if isinstance(t, dict) and t.get("name"))
    return {"name": match.get("name"),
            "collection": coll.get("name") if isinstance(coll, dict) else coll,
            "description": match.get("description"),
            "url": (match.get("url") or "").rstrip("/"),
            "tags": tags}

def seed():
    ensure_token()
    # reset: delete parity link(s), then the Nature tag
    for lnk in list_links():
        if URL in (lnk.get("url") or "") or lnk.get("name") == NAME:
            req("DELETE", f"/api/v1/links/{lnk['id']}")
    code, out = req("GET", "/api/v1/tags")
    for t in _items(out):
        if isinstance(t, dict) and t.get("name") == TAG:
            req("DELETE", f"/api/v1/tags/{t['id']}")
    # ensure collection
    code, out = req("GET", "/api/v1/collections")
    colls = _items(out)
    if not any(isinstance(c, dict) and c.get("name") == COLL for c in colls):
        req("POST", "/api/v1/collections",
            {"name": COLL, "description": "", "color": "#0ea5e9",
             "isPublic": False})
        code, out = req("GET", "/api/v1/collections")
        colls = _items(out)
    code, out = req("GET", "/api/v1/tags")
    tag_names = [t.get("name") for t in _items(out) if isinstance(t, dict)]
    before = {"collection_present": any(
                  isinstance(c, dict) and c.get("name") == COLL for c in colls),
              "nature_tag_present": TAG in tag_names,
              "link": get()}
    print("SEED", json.dumps(before), flush=True)
    if not before["collection_present"] or before["nature_tag_present"]:
        raise RuntimeError(f"seed gate failed: {before}")
    return before

# ---------- app journey ----------
def ui(tag):
    r = dump(tag)
    print("UI", tag, texts(r), flush=True)
    return r

def tap_labels(labels, tag):
    tap_any([], labels, tag)
    time.sleep(2)
    return ui(tag + "-after")

def login(tag):
    """Explore 51715777078: Welcome -> Get Started -> Login (cloud
    default) with 'Change server' link, Email-or-Username + Password
    EditTexts (placeholder as text), Login button."""
    steps = []
    for _ in range(3):  # ANR flake 51719544333: tap Wait, re-dump
        r = dump(tag + "-anr-probe")
        if find(r, substr="isn't responding"):
            try_tap([], ["Wait"], tag + "-anr-wait"); time.sleep(5)
            continue
        break
    if try_tap([], ["Get Started", "Get started"], tag + "-getstarted"):
        steps.append("tap Get Started")
    time.sleep(2); ui(tag + "-loginform")
    if try_tap([], ["Change server"], tag + "-changeserver"):
        steps.append("tap Change server")
    time.sleep(2); r = ui(tag + "-serverform")
    # server field: EditText showing cloud URL / placeholder
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    print("server edits", [(n.get("text"), n.get("bounds")) for n in edits],
          flush=True)
    if edits:
        tap_node(edits[0]); time.sleep(0.8)
        clear_field(); type_value(APP_URL)
        steps += ["tap server field", "type server URL"]
    else:
        set_field([], ["Server", "URL", "Instance"], APP_URL, tag + "-server")
        steps += ["tap server field", "type server URL"]
    # Server field is inline on the login form (explore 51717223981);
    # no save button. NEVER tap OK here: substring matches
    # 'Login with Access Token' and switches auth mode.
    hide_kb(); ui(tag + "-servertyped")
    set_field([], ["Email or Username", "Username", "Email"], LW_USER,
              tag + "-user")
    steps += ["tap username field", "type username"]
    set_field([], ["Password"], PASS, tag + "-pass")
    steps += ["tap password field", "type password"]
    hide_kb(); ui(tag + "-loginfilled")
    tap_labels(["Login", "Sign in", "Log in"], tag + "-loginbtn")
    steps.append("tap Login")
    time.sleep(6)
    r = ui(tag + "-afterlogin")
    if find(r, substr="Invalid credentials"):
        raise RuntimeError(f"login gate: Invalid credentials ui={texts(r)}")
    print("LOGIN STEPS", steps, flush=True)
    return steps


def arm(apk, tag, second=False):
    before = seed()
    install(PKG, apk)
    launch(PKG, tag)
    ui(tag + "-login0")
    login_steps = login(tag)
    time.sleep(4)
    ui(tag + "-home")
    steps = []
    # 1. Links tab (Dashboard has no +; explore 51718329226), then +
    tap_labels(["Links"], tag + "-linkstab")
    steps.append("tap Links tab")
    time.sleep(2); ui(tag + "-links")
    added = try_tap([], ["Add link", "New Link", "New link", "Add", "+"],
                    tag + "-add")
    if not added:
        # No + on Dashboard/Links (51718329226/51720753384 screenshot):
        # try Collections -> Reading Parity -> add there.
        print("add: trying Collections route", flush=True)
        tap_labels(["Collections"], tag + "-colltab")
        steps.append("tap Collections tab")
        time.sleep(2); ui(tag + "-collections")
        if try_tap([], [COLL], tag + "-collopen"):
            steps.append("tap Reading Parity collection")
        time.sleep(2); ui(tag + "-colldetail")
        added = try_tap([], ["Add link", "New Link", "New link", "Add", "+"],
                        tag + "-add2")
        if not added:
            for (x, y) in [(950, 2050), (950, 1900), (540, 2050), (950, 300)]:
                print("add: FAB coords", x, y, flush=True)
                adb("shell", "input", "tap", str(x), str(y)); time.sleep(2)
                r = ui(tag + "-addtry")
                if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
                    added = True; break
    steps.append("tap +/add")
    ui(tag + "-addform")
    # 2-3. URL field + type
    try:
        set_field([], ["URL", "Link", "Enter a URL", "Paste a link"], URL,
                  tag + "-url")
    except Exception as e:
        print("url field fallback", e, flush=True)
        r = ui(tag + "-urlfb")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if not edits:
            raise
        tap_node(edits[0]); clear_field(); type_value(URL)
    steps += ["tap URL field", "type URL"]
    ui(tag + "-urltyped")
    # 4. Save to Linkwarden
    tap_labels(["Save to Linkwarden", "Save Link", "Save", "Add Link", "Add"],
               tag + "-savelink")
    steps.append("tap Save to Linkwarden")
    time.sleep(5)
    ui(tag + "-afteradd")
    # 5. Open edit sheet. Primary: tap the link, then Edit.
    #    Second route: long-press / overflow on the link first.
    opened = False
    if second:
        try:
            long_press_text("example.com", tag + "-lp")
            if try_tap([], ["Edit", "Edit link"], tag + "-lpedit"):
                opened = True
        except Exception as e:
            print("second-route long-press miss", e, flush=True)
    if not opened:
        # tap link card (name may be fetched title; url text present)
        r = ui(tag + "-list")
        hit = find(r, substr="example.com") or find(r, substr=NAME)
        if hit:
            tap_node(hit[0]); time.sleep(3)
            steps.append("tap link card")
        ui(tag + "-detail")
        if try_tap([], ["Edit", "Edit link"], tag + "-edit"):
            steps.append("tap Edit")
            opened = True
        else:
            # overflow menu then Edit
            if try_tap([], ["More options", "More", "⋮", "…"], tag + "-overflow"):
                steps.append("tap overflow")
                ui(tag + "-menu")
                if try_tap([], ["Edit", "Edit link"], tag + "-menuedit"):
                    steps.append("tap Edit (menu)")
                    opened = True
    time.sleep(2)
    ui(tag + "-editsheet")
    if not opened:
        print("WARN edit sheet entry not confirmed; continuing adaptively",
              flush=True)
    # 6-7. Name
    set_field([], ["Name", "Title"], NAME, tag + "-name")
    steps += ["tap Name field", "clear+type name"]
    hide_kb(); ui(tag + "-named")
    # 8-9. Collection
    if try_tap([], ["Collection", "Unorganized", "Select collection"],
               tag + "-collrow"):
        steps.append("tap collection row")
        ui(tag + "-collpick")
        tap_labels([COLL], tag + "-collpick2")
        steps.append("tap Reading Parity")
        ui(tag + "-colldone")
    # 10-12. Tags: No tags row, type Nature, Add tag (bug step)
    if try_tap([], ["No tags", "Tags", "Add tags", "Select tags"],
               tag + "-tagsrow"):
        steps.append("tap tags row")
    ui(tag + "-tagpick")
    try:
        set_field([], ["Search tags", "Search", "Tags"], TAG, tag + "-tagsearch")
        steps += ["tap Search tags", "type Nature"]
    except Exception as e:
        print("tag search field miss", e, flush=True)
        type_value(TAG); steps.append("type Nature")
    time.sleep(2)
    r = ui(tag + "-tagtyped")  # buggy: 'No tags match', no create option
    add_labels = [f'Add tag "{TAG}"', f"Add tag '{TAG}'", f"Add {TAG}",
                  "Create tag", "Add tag"]
    if any(find(r, substr=lab) for lab in add_labels):
        tap_labels(add_labels, tag + "-addtag")
        steps.append('tap Add tag "Nature"')
    else:
        print("BUG STEP: no Add-tag affordance; ui=", texts(r), flush=True)
        dump(tag + "-buggy-no-add-tag")
    ui(tag + "-tagdone")
    # 13. Back from tag picker if still in it
    r = ui(tag + "-preback")
    if find(r, substr="Search tags") or find(r, substr="No tags match"):
        back(); steps.append("tap Back (tag picker)")
        time.sleep(2); ui(tag + "-back")
    # 14. Description
    try:
        set_field([], ["Description"], DESC, tag + "-desc")
        steps += ["tap Description field", "type description"]
    except Exception as e:
        print("description field miss (scroll?)", e, flush=True)
        scroll_to("Description", tag + "-descscroll")
        set_field([], ["Description"], DESC, tag + "-desc2")
        steps += ["scroll to Description", "tap+type description"]
    hide_kb(); ui(tag + "-descdone")
    # 15. Save
    tap_labels(["Save", "Done", "Update"], tag + "-save")
    steps.append("tap Save")
    time.sleep(5)
    ui(tag + "-saved")
    after = get()
    print("RESULT", tag, json.dumps(after), "steps", steps, flush=True)
    return {"tag": tag, "before": before, "after": after,
            "login_steps": login_steps, "steps": steps}

def arm_safe(apk, tag, second=False):
    try:
        return arm(apk, tag, second=second)
    except Exception as e:
        print("ARM ERROR", tag, repr(e), flush=True)
        try:
            ui(tag + "-error")
        except Exception:
            pass
        try:
            after = get()
        except Exception as e2:
            after = {"error": str(e2)}
        return {"tag": tag, "before": None, "after": after,
                "error": repr(e)}

if __name__ == "__main__":
    run_main(arm_safe)
