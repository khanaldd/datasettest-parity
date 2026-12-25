#!/usr/bin/env python3
"""seadroid-901: re-sharing a file regenerates share link, old expires.
Buggy <=2.2.45 GetShareLinkTask deletes existing links then creates new;
fixed 2.2.46 (61761eb, PR #937) returns existing link.
Seed (API, not agent steps): library Parity901 / folder Shared / file
report-parity901.txt, no share link. Agent: login, open library/folder,
file menu > Share > Share link (creates link1), reopen Share > Share link.
Check via GET /api/v2.1/share-links/ token hash after 1st vs 2nd share.
Second route: same on folder Shared with buggy build.
MODE=explore: one buggy run with dumps. MODE=full: buggy x3, fixed x3, second.
"""
import json, os, sys, time, hashlib, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from ui import adb, dump, texts, find, tap_node, tap_text, back, set_field_by_rid, tap_rid, center

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
MODE = os.environ.get("MODE", "explore")
BASE = "http://127.0.0.1:12951"
EMU = "http://10.0.2.2:12951"
USER = "parity901@example.com"; PASS = "Parity901pass"
LIB = "Parity901"; FOLDER = "ParityFolder901"; FILE = "report-parity901.txt"
PKG = "com.seafile.seadroid2"
_token = None

def req(method, path, data=None, form=False):
    global _token
    url = BASE + path
    body = None; headers = {}
    if data is not None:
        if form:
            body = urllib.parse.urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            body = json.dumps(data).encode(); headers["Content-Type"] = "application/json"
    if _token: headers["Authorization"] = "Token " + _token
    r = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode(errors="replace")
            try: return resp.status, json.loads(raw)
            except Exception: return resp.status, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw

def wait_ready(timeout=600):
    global _token
    t = time.time()
    while time.time() - t < timeout:
        try:
            st, b = req("POST", "/api2/auth-token/", {"username": USER, "password": PASS}, form=True)
            if st == 200 and isinstance(b, dict) and b.get("token"):
                _token = b["token"]; print("server ready, auth ok", flush=True); return
            print("auth wait", st, str(b)[:200], flush=True)
        except Exception as e:
            print("auth wait exc", e, flush=True)
        time.sleep(5)
    raise RuntimeError("server not ready")

def share_links(repo_id, path):
    q = urllib.parse.urlencode({"repo_id": repo_id, "path": path})
    st, b = req("GET", "/api/v2.1/share-links/?" + q)
    print("share-links", path, st, "count", len(b) if isinstance(b,list) else type(b).__name__, flush=True)
    items = []
    if isinstance(b, list): items = b
    elif isinstance(b, dict):
        for k in ("share_links", "links", "data"):
            if isinstance(b.get(k), list): items = b[k]; break
        if not items and b.get("token"): items = [b]
    toks = []
    for it in items:
        if isinstance(it, dict):
            tok = it.get("token") or ""
            if not tok and it.get("link"):
                tok = it["link"].rstrip("/").split("/")[-1]
            if tok: toks.append(tok)
    return toks

def seed():
    wait_ready()
    st, repos = req("GET", "/api2/repos/")
    if isinstance(repos, list):
        for r in repos:
            if r.get("name") == LIB:
                print("delete old lib", r.get("id"), req("DELETE", f"/api2/repos/{r['id']}/")[0], flush=True)
    st, b = req("POST", "/api2/repos/", {"name": LIB}, form=True)
    print("create lib", st, (b.get("repo_name") if isinstance(b,dict) else str(b)[:120]), flush=True)
    repo_id = b.get("repo_id") or b.get("id") if isinstance(b, dict) else None
    if not repo_id:
        st, repos = req("GET", "/api2/repos/")
        repo_id = [r["id"] for r in repos if r.get("name") == LIB][0]
    print("repo_id", repo_id, flush=True)
    print("mkdir", req("POST", f"/api2/repos/{repo_id}/dir/?p=/{FOLDER}", {"operation": "mkdir"}, form=True), flush=True)
    print("mkfile", req("POST", f"/api2/repos/{repo_id}/file/?p=/{FOLDER}/{FILE}", {"operation": "create"}, form=True), flush=True)
    assert share_links(repo_id, f"/{FOLDER}/{FILE}") == [], "seed must start with no share link"
    return repo_id

def wait_text(substr, name, timeout=60):
    t = time.time()
    while time.time() - t < timeout:
        r = dump(name)
        if find(r, substr=substr): return r
        time.sleep(2)
    print("UI timeout", substr, texts(dump(name + "-timeout")), flush=True)
    raise RuntimeError(f"text timeout: {substr}")

def install(apk):
    adb("uninstall", PKG); time.sleep(1)
    r = adb("install", "-r", "-g", apk)
    print("install", apk, r.stdout[-300:], r.stderr[-300:], flush=True)
    adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(4)

def login(tag):
    r = dump(tag + "-launch"); print("UI launch", texts(r), flush=True)
    if find(r, substr="Add Account"):
        tap_text("Add Account", tag + "-addaccount"); time.sleep(2)
        r = dump(tag + "-choose"); print("UI choose", texts(r), flush=True)
    if find(r, substr="Other Seafile Server"):
        tap_text("Other Seafile Server", tag + "-other"); time.sleep(2)
    r = dump(tag + "-login"); print("UI login", texts(r), flush=True)
    # server_url prefilled "http://"; bare host:port is the expected form
    # (email field is AutoCompleteTextView, label matching misses it)
    set_field_by_rid("server_url", "10.0.2.2:12951", tag + "-server")
    set_field_by_rid("email_address", USER, tag + "-email")
    set_field_by_rid("password", PASS, tag + "-pass")
    back()  # hide keyboard
    tap_rid("login_button", tag + "-loginbtn")  # title also says Log In
    # exact library name (substring matches the email field)
    t = time.time()
    while time.time() - t < 90:
        r = dump(tag + "-libs")
        if [n for n in find(r, substr=LIB) if n.get("text", "").strip() == LIB]:
            break
        time.sleep(2)
    else:
        print("UI libs timeout", texts(r), flush=True)
        raise RuntimeError("library not visible after login")
    print("login ok, library visible", flush=True)

def open_share_menu(item_text, tag):
    """From folder/file list: tap item row overflow (right side) or long-press,
    then Share, then Share link (exact, not password variant)."""
    r = dump(tag + "-list"); print("UI list", texts(r), flush=True)
    rows = [n for n in find(r, substr=item_text) if n.get("text", "").strip() == item_text]
    if not rows: raise RuntimeError(f"item not found {item_text}: {texts(r)}")
    x, y = center(rows[0])
    # overflow/more button usually at right edge of row
    w = 1080
    m = rows[0].get("bounds", "")
    adb("shell", "input", "tap", str(w - 60), str(y)); time.sleep(2)
    r = dump(tag + "-sheet"); print("UI sheet", texts(r), flush=True)
    if not find(r, substr="Share"):
        # try long-press on row
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900"); time.sleep(2)
        r = dump(tag + "-sheet2"); print("UI sheet2", texts(r), flush=True)
    tap_text("Share", tag + "-share")
    time.sleep(1.5)
    r = dump(tag + "-shareopts"); print("UI shareopts", texts(r), flush=True)
    # exact "Share link" only
    exact = [n for n in find(r, substr="Share link") if n.get("text", "").strip() == "Share link"]
    if exact: tap_node(exact[0])
    else: tap_text("Share link", tag + "-sharelink")
    # app chooser appears; Copy link is what runs GetShareLinkTask
    time.sleep(1.5)
    r = dump(tag + "-chooser"); print("UI chooser", texts(r), flush=True)
    tap_text("Copy link", tag + "-copylink")

def run_once(apk, tag, target="file"):
    repo_id = seed()
    path = f"/{FOLDER}/{FILE}" if target == "file" else f"/{FOLDER}"
    install(apk)
    login(tag)
    tap_text(LIB, tag + "-openlib"); time.sleep(2)
    if target == "file":
        tap_text(FOLDER, tag + "-openfolder"); time.sleep(2)
        item = FILE
    else:
        item = FOLDER
    # first share
    open_share_menu(item, tag + "-first")
    toks1 = []
    for _ in range(30):
        toks1 = share_links(repo_id, path)
        if toks1: break
        time.sleep(2)
    print(tag, "after first share tokens", [hashlib.sha256(t.encode()).hexdigest()[:12] for t in toks1], flush=True)
    if not toks1:
        st, allb = req("GET", "/api/v2.1/share-links/?repo_id=" + repo_id)
        print("repo-wide share-links", st, [(x.get("path"), hashlib.sha256((x.get("token") or "").encode()).hexdigest()[:12]) for x in allb] if isinstance(allb, list) else str(allb)[:300], flush=True)
    dump(tag + "-after-save-1")
    if not toks1: raise RuntimeError("no share link after first share")
    # dismiss any result dialog / return to list
    for i in range(3):
        r = dump(tag + f"-dismiss{i}")
        if find(r, substr=item) and not find(r, substr="Share link with password"):
            # still might be dialog over list; check for OK/Copy buttons
            if not [n for n in find(r, substr="OK") if n.get("text", "").strip() == "OK"]:
                break
        back(); time.sleep(1)
    # second share (the bug step)
    open_share_menu(item, tag + "-second")
    time.sleep(4)
    toks2 = share_links(repo_id, path)
    print(tag, "after second share tokens", [hashlib.sha256(t.encode()).hexdigest()[:12] for t in toks2], flush=True)
    dump(tag + "-after-save")
    after = {"same_token": bool(toks1 and toks2 and toks1[0] in toks2), "links": len(toks2)}
    return {"tag": tag, "before": {"links": 0, "first_token_hash": hashlib.sha256(toks1[0].encode()).hexdigest()[:12]},
            "after": after,
            "detail": {"second_token_hashes": [hashlib.sha256(t.encode()).hexdigest()[:12] for t in toks2]}}

def main():
    buggy = os.environ["BUGGY_APK"]; fixed = os.environ["FIXED_APK"]
    results = []
    if MODE == "explore":
        results.append(run_once(buggy, "explore-buggy"))
    else:
        for i in (1, 2, 3): results.append(run_once(buggy, f"buggy-{i}"))
        for i in (1, 2, 3): results.append(run_once(fixed, f"fixed-{i}"))
        results.append(run_once(buggy, "second-route", target="folder"))
    print("RESULTS", json.dumps(results), flush=True)
    json.dump(results, open(f"{EVID}/app-results.json", "w"), indent=2)

if __name__ == "__main__":
    main()
