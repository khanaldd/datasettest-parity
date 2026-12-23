#!/usr/bin/env python3
"""pinkt-335 prove harness (LOCAL PREP ONLY, not run/pushed).
Bug: Pinkt 3.1.1 "Remove from Read Later" does not send unread=false to
linkding 1.36.0, so bookmark.unread stays true. Fixed 3.2.0 + website: false.
Explore-first: MODE=explore runs one buggy arm, dumping every screen and
printing raw API responses (token value never printed). Full: buggy x3,
fixed x3, second-route (edit-form toggle off instead of long-press remove).
API seed/check: linkding REST /api/bookmarks/ (Token auth; token scraped
from the made-up superuser's Integrations settings page at seed time,
kept in memory / evidence state file only, never printed)."""
import os, sys, json, time, re, urllib.request, urllib.parse, http.cookiejar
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

PORT = 12130
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
URL = "https://example.com/parity-pinkt-335"
TITLE = "Parity Pinkt 335"
PKG = "com.fibelatti.pinboard"
_token = None


def _opener():
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj)), cj


def _login_session():
    op, cj = _opener()
    html = op.open(BASE + "/login/", timeout=20).read().decode("utf-8", "ignore")
    m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html)
    data = urllib.parse.urlencode({"csrfmiddlewaretoken": m.group(1) if m else "",
                                   "username": USER, "password": PASS}).encode()
    req = urllib.request.Request(BASE + "/login/", data=data,
                                 headers={"Referer": BASE + "/login/"})
    op.open(req, timeout=20).read()
    return op, cj


def api_token():
    global _token
    if _token:
        return _token
    op, _ = _login_session()
    for path in ["/settings/integrations", "/settings/integrations/", "/settings/general"]:
        try:
            html = op.open(BASE + path, timeout=20).read().decode("utf-8", "ignore")
            print("seed page", path, len(html), flush=True)
            # linkding shows the API token in a readonly input / code block
            for pat in [r'value="([0-9a-f]{40})"', r'>([0-9a-f]{40})<', r'token[^0-9a-f]{0,40}([0-9a-f]{40})']:
                m = re.search(pat, html, re.I)
                if m:
                    _token = m.group(1); return _token
        except Exception as e:
            print("seed page fail", path, e, flush=True)
    raise RuntimeError("linkding API token not found on settings pages (explore dumps needed)")


def api(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Token " + api_token(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read().decode("utf-8", "ignore")
        return json.loads(raw) if raw else {}


def find_bookmark():
    d = api("GET", "/api/bookmarks/?limit=100")
    rows = d.get("results", d if isinstance(d, list) else [])
    hits = [b for b in rows if b.get("url") == URL or b.get("title") == TITLE]
    print("bookmarks total", len(rows), "hits", [{k: b.get(k) for k in ("id", "url", "title", "unread", "tag_names")} for b in hits], flush=True)
    return hits[0] if hits else None


def seed():
    """Delete any prior parity bookmark so each arm starts identical."""
    for _ in range(5):
        b = find_bookmark()
        if not b:
            break
        api("DELETE", f"/api/bookmarks/{b['id']}/")
    return get()


def get():
    b = find_bookmark()
    if not b:
        return {"unread": None, "present": False}
    return {"unread": bool(b.get("unread")), "present": True}


def setup_account(tag):
    """Pinkt first-run: pick Linkding, enter server URL + API token."""
    r = dump(tag + "-setup0"); print("SETUP UI", texts(r), flush=True)
    try_tap([], ["Linkding"], tag + "-pick-linkding")
    time.sleep(1.5)
    set_field(["id/url", "id/server_url", "id/instance_url"], ["URL", "Server", "Instance", "Linkding URL"],
              APP_URL, tag + "-server")
    set_field(["id/token", "id/api_token", "id/password"], ["Token", "API token", "Password"],
              api_token(), tag + "-token")
    back()
    tap_any(["id/login", "id/save", "id/done"], ["Log in", "Login", "Sign in", "Save", "Continue", "Done"],
            tag + "-login")
    time.sleep(4)
    r = dump(tag + "-after-setup"); print("AFTER SETUP", texts(r), flush=True)


def bounds_of(n):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds", "") or "")
    return tuple(map(int, m.groups())) if m else None


def print_clickables(name):
    """Dump + print a CLICKABLES inventory; return (root, clickables).
    Explore 51275873157 died here with NameError: this helper (and
    bounds_of) was called but never defined -- setup/login had already
    succeeded. Inventory includes unlabelled small View/Image nodes,
    since the add control has no text/desc/rid on the main screen."""
    r = dump(name)
    cs = [n for n in nodes(r) if n.get("clickable") == "true"]
    inv = [(n.get("text"), n.get("content-desc"), n.get("resource-id"),
            n.get("class"), n.get("bounds"), n.get("clickable"))
           for n in nodes(r)
           if n.get("clickable") == "true" or n.get("text")
           or n.get("content-desc")
           or any(c in n.get("class", "") for c in ("View", "Image"))]
    print("CLICKABLES", name, inv, flush=True)
    return r, cs


def _add_form_open(r):
    """True if dump looks like the add-bookmark form, not Search/login:
    2+ EditTexts with a form label, or 1 EditText plus Save/Add-bookmark.
    (Login also has 2 EditTexts, so a bare count is not enough; a
    search box hint mentioning title/url must not count either.)"""
    es = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    if not es:
        return False
    t = " ".join(((n.get("text") or "") + " " + (n.get("content-desc") or ""))
                 for n in nodes(r)).lower()
    if "login" in t or "switch to" in t:
        return False
    if len(es) >= 2:
        return any(k in t for k in ["url", "title", "description", "tags",
                                    "read later", "save", "add bookmark"])
    return any(k in t for k in ["save", "add bookmark"])


def tap_add_bookmark(tag):
    """Open the add-bookmark form (pack step 1: 'Tap add bookmark').

    Explore 2026-12-23 (evidence-pinkt-335-explore-51273433134): login and
    Linkding setup worked, then this step failed -- main screen texts were
    only 'All Bookmarks', the empty-state lines, and bottom-bar icons
    Search/Sorting/Sync bookmarks (bounds x~200-515, y~2180-2243, i.e.
    left-of-centre, so more bottom-bar slots exist to their right); no Add
    text/desc/rid exists. Fallback ladder, each verified by _add_form_open
    and backing out of wrong screens:
      1. labelled Add/New/Create text/desc, then add/fab rid
      2. unlabelled clickable (or small non-clickable icon) candidates in
         the right/bottom area -- FAB above the bottom bar first
      3. overflow ('More options') menu -> Add item
      4. unlabelled top-bar icons (right side)
      5. long-press empty state / 'All Bookmarks' -> menu Add item
      6. coordinate guesses: FAB bottom-right, then bottom-bar slots to
         the right of the known Search/Sorting/Sync icons
    CLICKABLES inventory is printed first so the next explore log alone
    identifies the control even if every fallback misses."""
    r = dump(tag + "-add-anr-probe"); r = _common.dismiss_dialogs(r, tag + "-add")
    time.sleep(2)
    r, cs = print_clickables(tag + "-add-probe")
    print("UI", tag + "-add", texts(r), flush=True)
    width = max((bounds_of(n)[2] for n in nodes(r) if bounds_of(n)), default=1080)
    height = max((bounds_of(n)[3] for n in nodes(r) if bounds_of(n)), default=2400)
    known = {"Search", "Sorting", "Sync bookmarks"}

    main_sig = tuple(texts(r))

    def try_tap(node, what, coord=None):
        # Verified tap: success only if the add form actually opens.
        # A no-op tap (screen unchanged) must NOT be followed by back()
        # -- that would leave the main screen (login also has 2
        # EditTexts and could then false-positive as the add form).
        if coord is not None:
            print("tap add", what, coord, flush=True)
            adb("shell", "input", "tap", str(coord[0]), str(coord[1]))
        else:
            print("tap add", what, node.get("bounds") if node is not None else "",
                  flush=True)
            tap_node(node)
        time.sleep(1.5)
        r2 = dump(tag + "-add-candidate")
        print("UI", tag + "-add-candidate", texts(r2), flush=True)
        if _add_form_open(r2):
            return True
        if tuple(texts(r2)) == main_sig:
            print("tap add no-op, staying on main screen", what, flush=True)
            return False
        back(); time.sleep(1)
        r3 = dump(tag + "-add-back")
        print("UI", tag + "-add-back", texts(r3), flush=True)
        if "All Bookmarks" not in " ".join((x[0] or "") for x in texts(r3)):
            print("WARN not back on main screen, relaunching", flush=True)
            launch(PKG, tag + "-relaunch"); time.sleep(2)
            dump(tag + "-add-relaunched")
        return False

    def menu_add(r_menu, what):
        for lab in ["Add bookmark", "New bookmark", "Create bookmark", "Add", "Create", "New"]:
            f = [n for n in find(r_menu, substr=lab)
                 if (n.get("text") or "").strip().lower() == lab.lower()
                 or (n.get("content-desc") or "").strip().lower() == lab.lower()]
            if f and try_tap(f[0], what + " menu " + lab):
                return True
        return False

    # 1. labelled / rid (exact label only, verified by the form opening;
    # substring "Add"/"New" could match unrelated text)
    for lab in ["Add bookmark", "New bookmark", "Create bookmark", "Add", "Create", "New"]:
        exact = [n for n in nodes(r)
                 if (n.get("text") or "").strip().lower() == lab.lower()
                 or (n.get("content-desc") or "").strip().lower() == lab.lower()]
        if exact and try_tap(exact[0], "label " + lab):
            return
    for rid in ["add", "fab", "create", "new_bookmark"]:
        f = [n for n in cs if rid in (n.get("resource-id") or "").lower()]
        if f and try_tap(f[0], "rid " + rid):
            return

    def icon_candidates(root, clickables, ymin, ymax):
        """Small unlabelled nodes in a horizontal band, right half only.
        Includes non-clickable icons (Compose FAB child may carry no
        clickable flag; tapping its centre still hits the parent)."""
        out, seen = [], set()
        pool = list(clickables) + [n for n in nodes(root)
                                   if n.get("clickable") != "true"
                                   and any(c in n.get("class", "")
                                           for c in ("View", "Image"))]
        for n in pool:
            if (n.get("text") or "").strip() or (n.get("content-desc") or "").strip() in known:
                continue
            b = bounds_of(n)
            if not b:
                continue
            x1, y1, x2, y2 = b
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            if cx <= width / 2 or not (ymin <= cy <= ymax):
                continue
            if x2 - x1 >= width * 0.9 or x2 - x1 > 260 or y2 - y1 > 260:
                continue  # container, not an icon/FAB
            if (int(cx), int(cy)) in seen:
                continue
            seen.add((int(cx), int(cy)))
            out.append(n)
        return out

    # 2. FAB / bottom-bar unlabelled candidates, FAB (above bar) first
    cands = icon_candidates(r, cs, height * 0.62, height)
    # FAB band first, larger (FAB-sized) before small icons within a band
    cands.sort(key=lambda n: (0 if bounds_of(n)[3] < height * 0.89 else 1,
                              -((bounds_of(n)[2] - bounds_of(n)[0])
                                * (bounds_of(n)[3] - bounds_of(n)[1]))))
    print("add candidates", [(n.get("content-desc"), n.get("resource-id"),
                              n.get("class"), n.get("bounds")) for n in cands], flush=True)
    for n in cands[:4]:
        if try_tap(n, "candidate"):
            return

    # 3. overflow menu
    r, cs = print_clickables(tag + "-add-overflow-probe")
    over = [n for n in nodes(r) if (n.get("content-desc") or "").strip().lower()
            in ("more options", "more", "overflow", "menu")]
    if over:
        print("tap overflow", over[0].get("bounds"), flush=True)
        tap_node(over[0]); time.sleep(1.5)
        r2 = dump(tag + "-add-overflow-menu")
        print("UI", tag + "-add-overflow-menu", texts(r2), flush=True)
        if menu_add(r2, "overflow"):
            return
        if tuple(texts(r2)) != main_sig:
            back(); time.sleep(1)

    # 4. unlabelled top-bar icons
    r, cs = print_clickables(tag + "-add-topbar-probe")
    for n in icon_candidates(r, cs, 0, height * 0.12)[:4]:
        if try_tap(n, "topbar candidate"):
            return

    # 5. long-press empty state / header
    r = dump(tag + "-add-longpress-probe")
    for lab in ["No pins in this board", "All Bookmarks"]:
        f = find(r, substr=lab)
        if not f:
            continue
        x, y = center(f[0])
        print("long-press", lab, x, y, flush=True)
        adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900")
        time.sleep(1.5)
        r2 = dump(tag + "-add-longpress-menu")
        print("UI", tag + "-add-longpress-menu", texts(r2), flush=True)
        if menu_add(r2, "longpress"):
            return
        if tuple(texts(r2)) != main_sig:
            back(); time.sleep(1)
        break

    # 6. coordinate guesses: FAB, then bottom-bar slots right of Sync
    # (verified/no-op-safe via try_tap, same as node candidates)
    for fx, fy in [(0.88, 0.84), (0.88, 0.90), (0.55, 0.92),
                   (0.67, 0.92), (0.79, 0.92), (0.91, 0.92)]:
        x, y = int(width * fx), int(height * fy)
        if try_tap(None, "coordinate guess", coord=(x, y)):
            return
    raise RuntimeError("no add-bookmark control found; see CLICKABLES dump above ui=" + str(texts(r)))


def save_bookmark(tag):
    """Tap exact 'Save' only, verify via API, retry with refocus.

    Round4 51280890790: toggle+back() left the form with no Save node,
    substring tap hit the 'Save bookmark' title, nothing stored
    (present=false). Never substring-match Save; never back() first.
    If exact Save is absent, refocus the Title field (Save reappears
    while editing in earlier dumps), then exact-tap; last resort is
    the known Save bounds centre [929,181][996,224] -> (962,202),
    verified by the API poll, not assumed."""
    for attempt in range(4):
        r = dump(f"{tag}-save-probe{attempt}")
        print("SAVE UI", texts(r), flush=True)
        hit = [n for n in nodes(r)
               if (n.get("text") or "").strip() == "Save"
               or (n.get("content-desc") or "").strip() == "Save"]
        if hit:
            print("tap exact Save", hit[0].get("bounds"), flush=True)
            tap_node(hit[0])
        elif attempt == 0:
            title = [n for n in nodes(r) if "EditText" in n.get("class", "")
                     and (n.get("text") or "") == TITLE]
            if title:
                print("exact Save absent; refocusing Title field", flush=True)
                tap_node(title[0]); time.sleep(1.5); continue
            print("exact Save absent; tapping known Save centre", flush=True)
            adb("shell", "input", "tap", "962", "202")
        else:
            print("exact Save still absent; tapping known Save centre",
                  flush=True)
            adb("shell", "input", "tap", "962", "202")
        time.sleep(3)
        r = dump(f"{tag}-after-save{attempt}")
        print("AFTER SAVE", texts(r), flush=True)
        mid = get()
        print(tag, "save poll", attempt, mid, flush=True)
        if mid.get("present"):
            return mid
        # Form still open and nothing stored: loop (refocus/exact tap).
        if not any("Save bookmark" in (n.get("text") or "")
                   for n in nodes(r)):
            break
    return get()


def _toggle_right_of(label, want, tag):
    """51311751792: Private+Read later switches share a row; toggle_near
    picked Private (checked=true) and Read later stayed off. Pick the
    checkable to the RIGHT of the exact label."""
    for i in range(4):
        r=dump(tag+f"-probe{i}"); print("TOGGLE-RIGHT",label,texts(r),flush=True)
        lab=[n for n in nodes(r) if (n.get("text") or "")==label]
        if not lab:
            swipe("up",tag+f"-scroll{i}"); time.sleep(1.5); continue
        lx,ly=center(lab[0])
        checks=[n for n in nodes(r) if n.get("checkable")=="true" and center(n)[0]>lx and abs(center(n)[1]-ly)<160]
        if not checks: raise RuntimeError(f"no switch right of {label} ui={texts(r)}")
        sw=min(checks,key=lambda n:abs(center(n)[1]-ly))
        print("switch right of",label,sw.get("bounds"),"checked",sw.get("checked"),"want",want,flush=True)
        if (sw.get("checked")=="true")==want: return
        tap_node(sw); time.sleep(1.5)
    raise RuntimeError(f"toggle {label} did not reach {want}")

def create_bookmark(tag):
    tap_add_bookmark(tag)
    time.sleep(1.5)
    set_field(["id/url"], ["URL", "Link"], URL, tag + "-url")
    set_field(["id/title"], ["Title"], TITLE, tag + "-title")
    try:
        set_field(["id/description", "id/notes"], ["Description", "Notes"], "Read later removal check", tag + "-desc")
    except Exception as e:
        print("desc field optional miss", e, flush=True)
    # tags: type + confirm each if a tags field exists
    for i, t in enumerate(["parity", "readlater"]):
        try:
            set_field(["id/tags", "id/tag"], ["Tags", "Tag"], t, f"{tag}-tag{i}")
            adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(0.8)
        except Exception as e:
            print("tag field miss", t, e, flush=True); break
    _toggle_right_of("Read later", True, tag + "-readlater-on")
    for attempt in range(3):
        r = dump(tag + f"-readlater-verify{attempt}")
        checks = [n for n in nodes(r) if n.get("checkable") == "true"]
        lab0 = [n for n in nodes(r) if (n.get("text") or "") == "Read later"]
        _right=[n for n in checks if lab0 and center(n)[0]>center(lab0[0])[0]]
        near = min(_right, key=lambda n: abs(center(n)[1]-center(lab0[0])[1])) if _right else None
        print("readlater checkable states", [n.get("checked") for n in checks], "near", near.get("checked") if near is not None else None, flush=True)
        if near is not None and near.get("checked") == "true":
            break
        lab = [n for n in nodes(r) if (n.get("text") or "") == "Read later"]
        if lab:
            # tap row right side where switch lives
            x, y = center(lab[0]); adb("shell", "input", "tap", "950", str(y)); time.sleep(1.5)
    # No back() here: it hid the Save action in round4. Exact-Save tap
    # with API verification instead.
    mid = save_bookmark(tag)
    r = dump(tag + "-after-create"); print("AFTER CREATE", texts(r), flush=True)
    print(tag, "mid (expect unread=true)", mid, flush=True)
    if mid != {"unread": True, "present": True}:
        raise RuntimeError(f"create did not store unread=true: {mid}")


def do_task(tag, second=False):
    create_bookmark(tag)
    if not second:
        long_press_text(TITLE, tag + "-longpress")
        tap_any([], ["Remove from Read Later", "Remove from read later", "Mark as read"], tag + "-remove")
    else:
        # second route: open edit form, toggle Read later off, save
        long_press_text(TITLE, tag + "-longpress2")
        tap_any([], ["Edit"], tag + "-edit")
        time.sleep(1.5)
        _toggle_right_of("Read later", False, tag + "-readlater-off")
        save_bookmark(tag + "-edit")
    time.sleep(3)
    dump(tag + "-after-remove")


def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    install(PKG, apk); launch(PKG, tag); setup_account(tag); do_task(tag, second=second)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}


def main():
    mode = os.environ.get("MODE", "full")
    buggy, fixed = os.environ["BUGGY_APK"], os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"), "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
