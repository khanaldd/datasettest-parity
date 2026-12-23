"""Shared helpers for batch3 prove harnesses (LOCAL PREP ONLY, not run).
Pattern: ../harness/prove_tremotesf53.py. Explore-first: every screen is
dumped (png+xml) to EVIDENCE_DIR and UI texts printed, so an explore run
reveals actual labels/resource-ids before a full run is attempted.
Made-up accounts only; credentials come from env with made-up defaults for
the disposable local server, never real credentials."""
import os, re, time, shlex
from ui import *  # noqa: F401,F403  (adb, dump, find, texts, tap_*, nodes, center)

USER = os.environ.get("PARITY_USER", "parity")
PASS = os.environ.get("PARITY_PASS", "parity-madeup-pass-123")


def install(pkg, apk):
    adb("uninstall", pkg)
    r = adb("install", "-r", apk)
    print("install", apk, r.stdout, r.stderr, flush=True)
    if "Success" not in r.stdout:
        raise RuntimeError("install failed " + r.stdout + r.stderr)
    adb("shell", "pm", "clear", pkg)


def _exact_text(n, lab):
    return (n.get("text") or "").strip().lower() == lab.lower()

def _exact_desc(n, lab):
    return (n.get("content-desc") or "").strip().lower() == lab.lower()

def dismiss_permission_dialog(r, tag):
    if find(r, rid="permission_deny_button"):
        print("dismissing notification permission dialog at", tag, flush=True)
        tap_rid("permission_deny_button", tag + "-deny-notif"); time.sleep(2)
        return True
    return False

def dismiss_update_dialog(r, tag):
    """Tempus (800/969 explore 51278335543/44238): first launch stacks an
    'Update available' AlertDialog (Download now / Remind me later /
    Support me) over the login form; every setup tap/field then misses
    against the dialog. Dismiss with 'Remind me later' only -- never
    'Download now'/'Support me' (would leave the app). Returns True if
    a dialog was dismissed."""
    t = " ".join((x[0] or "") for x in texts(r))
    if "Update available" not in t and "new version of the app" not in t:
        return False
    for lab in ["Remind me later", "Not now", "Later", "Close", "Dismiss"]:
        hit = [n for n in nodes(r) if _exact_text(n, lab)]
        if hit:
            print("dismissing update dialog via", lab, "at", tag, flush=True)
            tap_node(hit[0]); time.sleep(2); return True
    print("update dialog present but no safe dismiss button ui=", texts(r), flush=True)
    return False

def launch(pkg, tag):
    adb("shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(4)
    r = dump(tag + "-launch")
    print("LAUNCH UI", texts(r), flush=True)
    # Permission prompt and/or update dialog may stack over first screen.
    for i in range(4):
        if dismiss_permission_dialog(r, tag):
            r = dump(tag + f"-launch-deny{i}"); continue
        if dismiss_update_dialog(r, tag):
            r = dump(tag + f"-launch-update{i}"); continue
        break
    print("LAUNCH2 UI", texts(r), flush=True)
    return r


def _tap_candidates(r, rids, labels):
    """Ranked tap targets. Exact content-desc beats substring text:
    qbitcontroller-254 save is desc-only 'Save' while substring 'Add'
    matched the 'Add Server' title, so the old order tapped the title
    and never saved. Exact+clickable beats exact label text (a field
    label 'Login' is exact text but not a button)."""
    ns = nodes(r)
    def click_rank(n):
        return 0 if n.get("clickable") == "true" else 1
    # 1. resource-id: exact suffix (…/id/save) before substring (save_server)
    for exact in (True, False):
        for rid in rids:
            hit = [n for n in ns if (n.get("resource-id", "").rsplit("/", 1)[-1].lower() == rid.lower()
                   if exact else rid.lower() in n.get("resource-id", "").lower())]
            if hit:
                return sorted(hit, key=click_rank)[0], f"rid {rid}"
    # 2. exact text/desc, clickable first, in caller label order per phase
    for phase in ("exact-click", "exact-desc", "exact-text",
                  "substr-click", "substr-desc", "substr-text"):
        for lab in labels:
            if phase == "exact-click":
                hit = [n for n in ns if _exact_text(n, lab) and n.get("clickable") == "true"]
            elif phase == "exact-desc":
                hit = [n for n in ns if _exact_desc(n, lab)]
            elif phase == "exact-text":
                hit = [n for n in ns if _exact_text(n, lab)]
            elif phase == "substr-click":
                hit = [n for n in ns if lab.lower() in (n.get("text") or "").lower()
                       and n.get("clickable") == "true"]
            elif phase == "substr-desc":
                hit = [n for n in ns if lab.lower() in (n.get("content-desc") or "").lower()]
            else:
                hit = [n for n in ns if lab.lower() in (n.get("text") or "").lower()]
            if hit:
                return hit[0], f"{phase} {lab}"
    return None, None

def tap_any(rids, labels, name, timeout=6):
    t0 = time.time(); r = None
    while True:
        r = dump(name + "-probe")
        print("UI", name, texts(r), flush=True)
        if dismiss_permission_dialog(r, name) or dismiss_update_dialog(r, name):
            t0 = time.time(); continue  # dialog ate the wait; restart clock
        node, how = _tap_candidates(r, rids, labels)
        if node is not None:
            print("tap_any", name, "via", how, node.get("bounds"), flush=True)
            return tap_node(node)
        if time.time() - t0 >= timeout:
            raise RuntimeError("no tap target " + name + " ui=" + str(texts(r)))
        time.sleep(1)

def try_tap(rids, labels, name):
    try:
        tap_any(rids, labels, name, timeout=4); return True
    except Exception as e:
        print("try_tap miss", name, e, flush=True); return False

def _type_into_node(node, val, name):
    """Clear fully, type shell-safely, verify non-empty (retry once).

    Round-3 corruption (lissen-337 server URL became http://1parity5,
    qbitcontroller-254 Name became the port): CTRL_A + 12-16 DEL does
    not clear a 20-char URL when select-all does not take in Compose,
    so the next value was spliced into the previous field. MOVE_END +
    60 DEL clears regardless of selection. Spaces go as %s (a raw
    space splits the device-shell command)."""
    rid = node.get("resource-id", "")
    for attempt in range(2):
        tap_node(node); time.sleep(0.8)
        adb("shell", "input", "keyevent", "KEYCODE_MOVE_END"); time.sleep(0.2)
        adb("shell", "input", "keyevent", "KEYCODE_CTRL_A"); time.sleep(0.3)
        adb("shell", "input", "keyevent", *(["KEYCODE_DEL"] * 60)); time.sleep(0.3)
        adb("shell", f"input text {shlex.quote(str(val).replace(' ', '%s'))}")
        time.sleep(0.8)
        r = dump(name + "-after")
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        same = [n for n in edits if rid and n.get("resource-id", "") == rid]
        if not same and edits:  # Compose fields have no rid: nearest centre
            cx, cy = center(node)
            same = [min(edits, key=lambda e: abs(center(e)[0] - cx) + abs(center(e)[1] - cy))]
        got = (same[0].get("text") or "").strip() if same else ""
        print("FIELD CHECK", name, "want", repr(str(val)), "got", repr(got), flush=True)
        if got:
            if got != str(val) and str(val) not in got and got not in str(val) \
                    and set(got) != {"\u2022"}:
                print("FIELD CHECK WARNING transformed/mismatched value at", name, flush=True)
            return r
        print("FIELD CHECK empty after typing, retry", attempt, name, flush=True)
        if same:
            node = same[0]
    raise RuntimeError(f"field {name} stayed empty after typing {val!r}")

def set_field_by_rid(rid, val, name):
    r = dump(name); print("UI", name, texts(r), flush=True)
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    exact = [n for n in edits if n.get("resource-id", "").rsplit("/", 1)[-1].lower() == rid.lower()]
    substr = [n for n in edits if rid.lower() in n.get("resource-id", "").lower()]
    hit = exact or substr
    if not hit:
        raise RuntimeError(f"field rid not found {rid} ui={texts(r)}")
    return _type_into_node(hit[0], val, name)

def set_field_by_label(label, val, name):
    """EditText for a label. NO edits[0] fallback when the label is
    absent: that fallback typed host/port into qbitcontroller-254's
    Name field and the username into lissen-337's Server URL field
    (its user field is labelled 'Login', so 'Username'/'User' missed
    and the first EditText was corrupted). Raising lets set_field()
    try the next label. Exact label beats substring ('Server' must
    not match the 'Connect to server' title); a Compose outlined-field
    label sits inside its EditText bounds, which wins outright."""
    r = dump(name); ns = nodes(r)
    print("UI", name, texts(r), flush=True)
    edits = [n for n in ns if "EditText" in n.get("class", "")]
    if not edits:
        raise RuntimeError(f"no EditText for {label}")
    labs = [n for n in ns if "EditText" not in n.get("class", "")
            and label.lower() in ((n.get("text") or "") + " " + (n.get("content-desc") or "")).lower()]
    if not labs:
        raise RuntimeError(f"label not found: {label}")
    def lab_rank(n):
        t = (n.get("text") or n.get("content-desc") or "").strip().lower()
        return (0 if t == label.lower() else 1 if t.startswith(label.lower()) else 2, len(t))
    lab = sorted(labs, key=lab_rank)[0]
    lx, ly = center(lab)
    def edit_rank(e):
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", e.get("bounds", ""))
        if m:
            x1, y1, x2, y2 = map(int, m.groups())
            if x1 <= lx <= x2 and y1 <= ly <= y2:
                return (0, 0)  # label inside the field (Compose outlined)
        ey = center(e)[1]
        return (1, abs(ey - ly) + (0 if ey >= ly - 10 else 500))
    target = min(edits, key=edit_rank)
    print("field label", label, "->", target.get("resource-id"), target.get("bounds"), flush=True)
    return _type_into_node(target, val, name)

def set_field(rids, labels, val, name):
    r = dump(name + "-probe")
    print("UI", name, texts(r), flush=True)
    if dismiss_update_dialog(r, name):
        r = dump(name + "-probe2"); print("UI", name, texts(r), flush=True)
    for rid in rids:
        if find(r, rid=rid):
            try:
                set_field_by_rid(rid, val, name); return
            except Exception as e:
                print("set_field rid skip", rid, e, flush=True)
    for lab in labels:
        try:
            set_field_by_label(lab, val, name); return
        except Exception as e:
            print("set_field skip", lab, e, flush=True)
    raise RuntimeError("no field " + name + " ui=" + str(texts(r)))

def hide_kb():
    """BACK only if the keyboard is actually up; a blind back() with no
    keyboard navigates away from the form (owncloud-4222 whatsNew /
    login screens). Ask InputMethodManager, fall back to focus."""
    out = adb("shell", "dumpsys", "input_method").stdout
    if "mInputShown=true" in out or "mIsInputViewShown=true" in out:
        back(); time.sleep(0.8); return
    if "mInputShown=false" in out:
        print("hide_kb: keyboard not shown, skipping back()", flush=True); return
    r = dump("hide-kb-probe")
    if any(n.get("focused") == "true" for n in nodes(r)
           if "EditText" in n.get("class", "")):
        back(); time.sleep(0.8)
    else:
        print("hide_kb: no focused EditText, skipping back()", flush=True)

def scroll_to(substr, name, tries=5):
    for i in range(tries):
        r = dump(f"{name}-scroll{i}")
        if find(r, substr=substr):
            return r
        adb("shell", "input", "swipe", "540", "1800", "540", "700", "300"); time.sleep(1)
    raise RuntimeError(f"scroll_to not found {substr} ui={texts(r)}")


def long_press_text(substr, name):
    r = dump(name + "-probe")
    f = find(r, substr=substr)
    if not f:
        raise RuntimeError(f"long-press target not found {substr} ui={texts(r)}")
    x, y = center(f[0])
    adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "900"); time.sleep(1.5)
    r = dump(name + "-menu"); print("LONGPRESS MENU", texts(r), flush=True)
    return r


def toggle_near(label, want_checked, name):
    """Tap a checkable/switch near label only if its state != want_checked.
    If no checkable node is exposed, tap the label row (most pref UIs toggle)."""
    r = scroll_to(label, name)
    cands = [n for n in nodes(r)
             if label.lower() in (n.get("text", "") + " " + n.get("content-desc", "")).lower()]
    checkable = [n for n in nodes(r) if n.get("checkable") == "true"]
    print("TOGGLE", label, "cands", [(n.get("text"), n.get("resource-id"), n.get("checked")) for n in cands],
          "checkable", [(n.get("text"), n.get("resource-id"), n.get("checked")) for n in checkable], flush=True)
    target = None
    if cands:
        lx, ly = center(cands[0])
        near = [n for n in checkable if abs(center(n)[1] - ly) < 160]
        if near:
            target = min(near, key=lambda n: abs(center(n)[1] - ly))
        elif cands[0].get("checkable") == "true":
            target = cands[0]
    if target is not None:
        if (target.get("checked") == "true") == want_checked:
            print("toggle already", want_checked, label, flush=True); return
        tap_node(target)
    elif cands:
        tap_node(cands[0])  # state unknown; explore dump shows result
    else:
        raise RuntimeError(f"toggle label not found {label} ui={texts(r)}")
    time.sleep(1.2); dump(name + "-after")


def run_main(arm):
    """Full arms: buggy x3, fixed x3, second-route (buggy, alt route).
    MODE=explore: one buggy arm, dumps only purpose is label discovery."""
    import json
    mode = os.environ.get("MODE", "full")
    buggy, fixed = os.environ["BUGGY_APK"], os.environ["FIXED_APK"]
    results = []
    if mode == "explore":
        results.append(arm(buggy, "explore-buggy"))
    else:
        for i in range(1, 4): results.append(arm(buggy, f"buggy-{i}"))
        for i in range(1, 4): results.append(arm(fixed, f"fixed-{i}"))
        results.append(arm(buggy, "second-route", second=True))
    json.dump(results, open(os.path.join(os.environ.get("EVIDENCE_DIR", "evidence"),
              "app-results.json"), "w"), indent=2)
    print(json.dumps(results, indent=2))


def install_discover(apk, tag, known_pkg=""):
    """Install fresh; discover package by pm-list diff if not known (vicu)."""
    before=set(adb("shell","pm","list","packages").stdout.split())
    if known_pkg: adb("uninstall", known_pkg)
    r=adb("install","-r",apk); print("install",apk,r.stdout,r.stderr,flush=True)
    if "Success" not in r.stdout: raise RuntimeError("install failed "+r.stdout+r.stderr)
    after=set(adb("shell","pm","list","packages").stdout.split())
    new=sorted(x[8:] for x in after-before)
    pkg=os.environ.get("APP_PKG") or known_pkg or (new[0] if new else "")
    print(tag,"package",pkg,"new",new,flush=True)
    if not pkg: raise RuntimeError("package discovery failed; set APP_PKG from aapt badging")
    adb("shell","pm","clear",pkg)
    return pkg

def swipe(direction, name):
    coords={"left":(900,1200,200,1200),"right":(200,1200,900,1200),
            "up":(540,1800,540,700),"down":(540,700,540,1800)}[direction]
    adb("shell","input","swipe",*[str(c) for c in coords],"300"); time.sleep(1.5)
    r=dump(name); print("SWIPE",direction,name,texts(r),flush=True); return r

def type_text(val, name):
    adb("shell", f"input text {shlex.quote(str(val).replace(chr(32), chr(37)+chr(115)))}"); time.sleep(0.8); dump(name+"-typed")

def setup_server_login(tag, app_url, user=None, password=None, extra_fields=()):
    """Generic server+user+pass setup with label/rid fallbacks, dumps each step.
    extra_fields: [(rids,labels,value,name)] filled before submit (e.g. PAT)."""
    user=user or USER; password=password or PASS
    r=dump(tag+"-setup0"); print("SETUP UI",texts(r),flush=True)
    # Onboarding/whatsNew (owncloud-4222: SKIP over the login screen)
    # and update dialogs stack over the form; clear them first.
    for _ in range(3):
        if dismiss_update_dialog(r,tag) or dismiss_permission_dialog(r,tag):
            r=dump(tag+"-setup0b"); continue
        skip=[n for n in nodes(r) if _exact_text(n,"SKIP") or _exact_text(n,"Skip")]
        if skip and not [n for n in nodes(r) if "EditText" in n.get("class","")]:
            print("setup: tapping onboarding SKIP",flush=True); tap_node(skip[0]); time.sleep(2)
            r=dump(tag+"-setup0c"); print("SETUP UI after SKIP",texts(r),flush=True); continue
        break
    if not [n for n in nodes(r) if "EditText" in n.get("class","")]:
        for lab in ["Add account","Add server","Get started","Log in","Login","Sign in","Connect","Continue"]:
            if find(r,substr=lab):
                try_tap([],[lab],tag+"-entry"); time.sleep(2); break
    dump(tag+"-setup1")
    # account-type pickers (Reader API / CalDAV / self-hosted) if present
    for lab in ["Reader API","Google Reader","CalDAV","Self-hosted","Self hosted","Own server","Custom server"]:
        rr=dump(tag+"-type-probe")
        if find(rr,substr=lab): try_tap([],[lab],tag+"-type"); time.sleep(1.5); break
    try:
        set_field(["server","url","host","address"],["Server address","Server URL","Server","URL","Host","Address"],app_url,tag+"-server")
    except Exception as e: print("server field miss",e,flush=True)
    for rids,labels,val,name in extra_fields:
        try: set_field(rids,labels,val,tag+"-"+name)
        except Exception as e: print("extra field miss",name,e,flush=True)
    for rids,labels,val,name in [(["username","user","email"],["Username","User name","Email","Login","User"],user,"user"),
                                 (["password"],["Password"],password,"pass")]:
        try: set_field(rids,labels,val,tag+"-"+name)
        except Exception as e: print(name,"field miss",e,flush=True)
    hide_kb(); dump(tag+"-setup-filled")
    tap_any(["login","connect","save","done","next"],["Connect","Log in","Login","Sign in","Save","Done","Next","Continue"],tag+"-submit")
    time.sleep(6); r=dump(tag+"-after-setup"); print("AFTER SETUP",texts(r),flush=True)
    for lab in ["Grant access","Allow","Continue","OK","Skip","Not now"]:
        rr=dump(tag+"-post-probe")
        if find(rr,substr=lab): try_tap([],[lab],tag+"-post"); time.sleep(2)
    dump(tag+"-ready")
