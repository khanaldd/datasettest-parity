#!/usr/bin/env python3
"""koharia-72 prove harness (LOCAL PREP ONLY, not run).
Bug: Koharia 0.3.0 mark-as-unread does not clear Komga readProgress
(completed=true, page=6 stays). Fixed 0.4.1 + Komga web: progress cleared
(normalized completed=false, page=0).
Seed: Komga first admin (claim/user-create variants printed), library over
./media bind mount with generated 6-page CBZ, scan, mark book completed via
PATCH read-progress before each arm. Made-up account only."""
import os, sys, json, time, zipfile, struct, zlib, base64
import urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from teamB_common import dismiss_anr, koharia_onboarding, koharia_setup
from common import dismiss_dialogs, exact_nodes, swipe

PORT, PKG = 12204, "app.koharia"
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
EMAIL = "parity@example.invalid"
_auth = base64.b64encode(f"{EMAIL}:{PASS}".encode()).decode()
_book_id = None

def req(method, path, body=None, auth=True, headers=None):
    r = urllib.request.Request(BASE + path, method=method,
        data=(json.dumps(body).encode() if body is not None
              else b"" if method != "GET" else None),
        headers={"Content-Type": "application/json",
                 **({"Authorization": "Basic " + _auth} if auth else {}),
                 **(headers or {})})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "ignore")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw[:500]

def ensure_admin():
    # Explore 51278299957: POST /api/v1/users -> 401 and
    # POST /api/v1/claim with a JSON body -> 400 "Required header
    # 'X-Komga-Email' is not present" (Komga 1.27.1). The claim API
    # takes the first admin's credentials as HEADERS
    # X-Komga-Email / X-Komga-Password with no body; the old code
    # retried the same wrong request 30x. Claim once per round,
    # verify via /users/me, and only fall back to user-create if
    # claim is not routed (404/405, older Komga).
    for i in range(30):
        code, d = req("GET", "/api/v2/users/me")
        print("komga me", code, str(d)[:300], flush=True)
        if code == 200:
            return
        code, d = req("POST", "/api/v1/claim", auth=False,
                      headers={"X-Komga-Email": EMAIL,
                               "X-Komga-Password": PASS})
        print("claim try /api/v1/claim (headers)", code, str(d)[:300], flush=True)
        if code in (200, 201, 204):
            code, d = req("GET", "/api/v2/users/me")
            print("komga me after claim", code, str(d)[:300], flush=True)
            if code == 200:
                return
        elif code in (404, 405):
            code, d = req("POST", "/api/v1/users",
                          {"email": EMAIL, "password": PASS,
                           "roles": ["ADMIN", "USER", "FILE_DOWNLOAD", "PAGE_STREAMING"]},
                          auth=False)
            print("claim fallback /api/v1/users", code, str(d)[:300], flush=True)
        time.sleep(2)
    raise RuntimeError("komga admin seed failed (see claim tries)")

def _png(w=200, h=300, rgb=(180, 60, 60)):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

def generate_cbz():
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(here, "..", "cases", "koharia-72", "docker", "media",
                     "Parity Series")
    os.makedirs(d, exist_ok=True)
    cbz = os.path.join(d, "Parity Book 1.cbz")
    if not (os.path.exists(cbz) and os.path.getsize(cbz) > 1000):
        with zipfile.ZipFile(cbz, "w") as z:
            for i in range(1, 7):
                z.writestr(f"{i:03d}.png", _png(rgb=(40 + i * 30, 80, 160)))
        print("generated cbz", cbz, os.path.getsize(cbz), flush=True)

def ensure_library_and_book(timeout=180):
    global _book_id
    generate_cbz()
    code, libs = req("GET", "/api/v1/libraries")
    print("libraries", code, str(libs)[:600], flush=True)
    lib_id = None
    if isinstance(libs, list):
        for l in libs:
            if l.get("name") == "Parity Library":
                lib_id = l.get("id")
    if not lib_id:
        code, d = req("POST", "/api/v1/libraries",
                      {"name": "Parity Library", "root": "/media",
                       "scanInterval": "DISABLED", "hashFiles": True})
        print("create library", code, str(d)[:600], flush=True)
        lib_id = d.get("id") if isinstance(d, dict) else None
    if lib_id:
        print("scan library", req("POST", f"/api/v1/libraries/{lib_id}/scan"), flush=True)
    t0 = time.time()
    while time.time() - t0 < timeout:
        code, d = req("GET", "/api/v1/books?search=" +
                      urllib.parse.quote("Parity Book") + "&size=20")
        rows = d.get("content") if isinstance(d, dict) else None
        print("books search", code, [(b.get("id"), b.get("name")) for b in (rows or [])],
              flush=True)
        if rows:
            _book_id = rows[0].get("id")
            return _book_id
        if lib_id:
            req("POST", f"/api/v1/libraries/{lib_id}/scan")
        time.sleep(5)
    raise RuntimeError("komga book not indexed (see scan/search dumps)")

def get():
    code, d = req("GET", f"/api/v1/books/{_book_id}")
    prog = d.get("readProgress") if isinstance(d, dict) else None
    print("book readProgress", code, prog, flush=True)
    if not prog:
        return {"completed": False, "page": 0}
    return {"completed": bool(prog.get("completed")), "page": int(prog.get("page") or 0)}

def seed():
    ensure_admin()
    ensure_library_and_book()
    # Reset then mark completed (page 6 of 6) as the pre-task state.
    print("delete progress", req("DELETE", f"/api/v1/books/{_book_id}/read-progress"), flush=True)
    code, d = req("PATCH", f"/api/v1/books/{_book_id}/read-progress",
                  {"page": 6, "completed": True})
    print("mark completed", code, str(d)[:400], flush=True)
    g = get()
    if g != {"completed": True, "page": 6}:
        print("WARNING seed progress != completed/6 (page semantics explore lock):", g,
              flush=True)
    return g

def _koh72_row(tag, row, val, nm):
    if not try_tap([], [row], tag + "-row-" + nm):
        print("koh72 row miss", row, flush=True); return False
    time.sleep(2); r = dump(tag + "-dialog-" + nm)
    eds = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if eds:
        tap_node(eds[0]); time.sleep(0.8); clear_field(); type_value(val)
        r = dump(tag + "-dialog-filled-" + nm)
        print("KOH72 FILLED", nm, [(n.get("text") or "")[:40] for n in nodes(r) if "EditText" in n.get("class", "")], flush=True)
    # 51743015437: teamB ENTER appended newline to username -> 401.
    ok = exact_nodes(r, "OK")
    if ok: tap_node(ok[0])
    time.sleep(2); dump(tag + "-dialog-done-" + nm)
    return True

def koh72_setup(tag):
    koharia_onboarding(tag)
    for step in range(16):
        r = dump(tag + f"-koh72-{step}"); r = dismiss_dialogs(r, tag)
        print("KOH72 UI", step, texts(r)[:14], flush=True)
        if exact_nodes(r, "Parity Series"):
            return
        if exact_nodes(r, "Server address") and exact_nodes(r, "Username"):
            _koh72_row(tag, "Server address", APP_URL, "url")
            _koh72_row(tag, "Username", EMAIL, "user")
            _koh72_row(tag, "Password", PASS, "pass")
            swipe("up", tag + "-koh72-scroll"); time.sleep(1.5)
            if not try_tap([], ["Save", "Connect", "Done"], tag + "-koh72-save"):
                adb("shell", "input", "tap", "1000", "215")
            time.sleep(8); dump(tag + "-koh72-saved")
            back(); time.sleep(3); return
        eds0 = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if eds0 and exact_nodes(r, "Name"):
            try: set_field(["name"], ["Name"], "Parity", tag + "-koh72-name")
            except Exception as e: print("koh72 name miss", e, flush=True)
            hide_kb()
            if try_tap([], ["Add", "Save", "Connect"], tag + "-koh72-add"):
                time.sleep(4); continue
        acted = False
        for lab in ("Add server", "Komga", "Next", "Continue", "Done", "Skip"):
            if exact_nodes(r, lab):
                try_tap([], [lab], tag + "-koh72-" + lab.replace(" ", "-").lower())
                time.sleep(3); acted = True; break
        if not acted:
            # Name dialog (Add server name field)
            eds = [n for n in nodes(r) if "EditText" in n.get("class", "")]
            if eds:
                try: set_field(["name"], ["Name"], "Parity", tag + "-koh72-name")
                except Exception as e: print("koh72 name miss", e, flush=True)
                hide_kb()
                if try_tap([], ["Add", "Save", "Connect"], tag + "-koh72-add"):
                    time.sleep(4); continue
            time.sleep(3)


def setup_account(tag):
    koh72_setup(tag)
    # 51736127210: after Save+back, Welcome onboarding returns;
    # Get started enters library.
    for i in range(14):
        r = dump(tag + f"-koh-getstarted{i}")
        print("KOHARIA GETSTARTED", i, texts(r)[:12], flush=True)
        if exact_nodes(r, "Parity Series"):
            return
        if any("nexuslauncher" in (n.get("resource-id") or "") for n in nodes(r)):
            # fixed 0.4.1: Save+Back exits to launcher (51778903817)
            launch(PKG, tag + "-relaunch"); time.sleep(5); continue
        # 51817209766: Get started -> "New version available" page;
        # dismissing it (Not now) returned to onboarding start, and
        # the old loop broke there. Handle each state explicitly.
        if exact_nodes(r, "Not now"):
            try_tap([], ["Not now"], tag + "-not-now"); time.sleep(3); continue
        if exact_nodes(r, "Get started"):
            try_tap([], ["Get started"], tag + "-get-started")
            time.sleep(6); continue
        # 51738967221: HTTP 401 library (connection not settled,
        # cf koharia100 51736932560) -> Retry.
        if any("401" in (n.get("text") or "") for n in nodes(r)):
            try_tap([], ["Retry"], tag + "-401-retry"); time.sleep(8); continue
        if exact_nodes(r, "Welcome!"):
            # Onboarding restarted after version-dialog dismiss;
            # server already saved, walk Next chain back to guide page.
            koharia_onboarding(tag + f"-redo{i}"); continue
        break

def do_task(tag, second=False):
    if second:
        # Alt route: reader toolbar menu mark unread
        # (51791275935 series overflow=Refresh/Share/Notes;
        #  51793111180 library long-press=no menu).
        tap_any([], ["Parity Series"], tag + "-series")
        time.sleep(2); dump(tag + "-series-page")
        tap_any([], ["Parity Book 1", "Parity Book"], tag + "-chapter")
        # 51784939844/51795204594: immersive "Got it" and the
        # "Server reading progress / Keep current position" dialog
        # appear in either order and late; single-shot taps missed
        # whichever came second. Loop until Mark as unread is tapped:
        # dismiss dialogs, centre-tap to reveal reader toolbar, open
        # its overflow, then tap Mark as unread in the menu.
        menu_tried = False
        for i in range(12):
            time.sleep(2); r = dump(tag + f"-reader-loop{i}")
            print("KOH72 READER", i, texts(r)[:14], flush=True)
            if exact_nodes(r, "Mark as unread") or exact_nodes(r, "Mark unread"):
                tap_any([], ["Mark as unread", "Mark unread"], tag + "-unread")
                break
            if exact_nodes(r, "Got it"):
                try_tap([], ["Got it"], tag + "-got-it"); continue
            if exact_nodes(r, "Keep current position"):
                try_tap([], ["Keep current position"], tag + "-keep-position")
                continue
            if exact_nodes(r, "More options") and not menu_tried:
                menu_tried = True
                tap_any([], ["More options"], tag + "-overflow")
                time.sleep(1.5); dump(tag + "-reader-menu"); continue
            if menu_tried and exact_nodes(r, "More options"):
                raise RuntimeError("reader menu has no Mark as unread: "
                                   + str(texts(r)))
            adb("shell", "input", "tap", "540", "1200")
        else:
            raise RuntimeError("reader second route never reached unread")
    else:
        tap_any([], ["Parity Series", "Parity Library", "Library"], tag + "-series")
        time.sleep(2); dump(tag + "-series-page")
        long_press_text("Parity Book", tag + "-longpress")
        tap_any([], ["Mark as unread", "Mark unread"], tag + "-unread")
    time.sleep(1.5); dump(tag + "-after-unread")
    try_tap([], ["OK", "Confirm", "Yes"], tag + "-confirm")
    time.sleep(3); dump(tag + "-final")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    time.sleep(3)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    if os.environ.get("MODE") == "explore-second":
        res = [arm(os.environ["BUGGY_APK"], "explore-second", second=True)]
        json.dump(res, open(os.path.join(
            os.environ.get("EVIDENCE_DIR", "evidence"),
            "app-results.json"), "w"), indent=2)
        print(json.dumps(res, indent=2))
    else:
        run_main(arm)
