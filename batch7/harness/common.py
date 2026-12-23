"""Shared helpers for batch7 prove harnesses (LOCAL PREP ONLY, not run).
Pattern: ../harness/prove_tremotesf53.py. Explore-first: every screen is
dumped (png+xml) to EVIDENCE_DIR and UI texts printed, so an explore run
reveals actual labels/resource-ids before a full run is attempted.
Made-up accounts only; credentials come from env with made-up defaults for
the disposable local server, never real credentials."""
import os, time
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


def launch(pkg, tag):
    adb("shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1")
    time.sleep(4)
    r = dump(tag + "-launch")
    print("LAUNCH UI", texts(r), flush=True)
    if find(r, rid="permission_deny_button"):
        tap_rid("permission_deny_button", tag + "-deny-notif"); time.sleep(2)
    return dump(tag + "-launch2")


def tap_any(rids, labels, name, timeout=6):
    r = dump(name + "-probe")
    print("UI", name, texts(r), flush=True)
    for rid in rids:
        if find(r, rid=rid):
            tap_rid(rid, name); return
    for lab in labels:
        try:
            tap_text(lab, name, timeout=timeout); return
        except Exception as e:
            print("tap_any skip", lab, e, flush=True)
    for lab in labels:
        try:
            tap_desc(lab, name + "-desc", timeout=3); return
        except Exception as e:
            print("tap_desc skip", lab, e, flush=True)
    raise RuntimeError("no tap target " + name + " ui=" + str(texts(r)))


def try_tap(rids, labels, name):
    try:
        tap_any(rids, labels, name, timeout=4); return True
    except Exception as e:
        print("try_tap miss", name, e, flush=True); return False


def set_field(rids, labels, val, name):
    r = dump(name + "-probe")
    print("UI", name, texts(r), flush=True)
    for rid in rids:
        if find(r, rid=rid):
            set_field_by_rid(rid, val, name); return
    for lab in labels:
        try:
            set_field_by_label(lab, val, name); return
        except Exception as e:
            print("set_field skip", lab, e, flush=True)
    raise RuntimeError("no field " + name + " ui=" + str(texts(r)))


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
    adb("shell","input","text",str(val).replace(" ","%s")); time.sleep(0.8); dump(name+"-typed")

def setup_server_login(tag, app_url, user=None, password=None, extra_fields=()):
    """Generic server+user+pass setup with label/rid fallbacks, dumps each step.
    extra_fields: [(rids,labels,value,name)] filled before submit (e.g. PAT)."""
    user=user or USER; password=password or PASS
    r=dump(tag+"-setup0"); print("SETUP UI",texts(r),flush=True)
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
    for rids,labels,val,name in [(["username","user","email","login"],["Username","User name","Email","User","Login"],user,"user"),
                                 (["password"],["Password"],password,"pass")]:
        try: set_field(rids,labels,val,tag+"-"+name)
        except Exception as e: print(name,"field miss",e,flush=True)
    hide_kb(); dump(tag+"-setup-filled")
    tap_any(["login","connect","save","done","next"],["Log in","Login","Sign in","Connect","Save","Done","Next","Continue"],tag+"-submit")
    time.sleep(6); r=dump(tag+"-after-setup"); print("AFTER SETUP",texts(r),flush=True)
    for lab in ["Grant access","Allow","Continue","OK","Skip","Not now"]:
        rr=dump(tag+"-post-probe")
        if find(rr,substr=lab): try_tap([],[lab],tag+"-post"); time.sleep(2)
    dump(tag+"-ready")
