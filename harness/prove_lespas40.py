#!/usr/bin/env python3
"""lespas-40: unhiding .ParityTrip overwrites ParityTrip, photo B lost; fixed/web preserve both (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login
PORT, PKG = 12901, "site.leos.apps.lespas"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def _davroot(c): return f"/remote.php/dav/files/{USER}/lespas/"  # app root (docker log 51307502030)
def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); cu = nc_client(PORT)
    print("mkcol lespas", dav(cu,"MKCOL",f"/remote.php/dav/files/{USER}/lespas/")[0], flush=True)
    import base64 as _b64
    _jpg = _b64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
    for folder, fn, body in [("ParityTrip","photo-A.jpg",_jpg+b"PARITY-A")]:
        print("mkcol", folder, dav(cu,"MKCOL",_davroot(cu)+folder+"/")[0], flush=True)
        print("put", fn, dav(cu,"PUT",_davroot(cu)+folder+"/"+fn,body,ctype="image/jpeg")[0], flush=True)
    print("SEED GATE: LesPas remote root may differ (explore: record root in app, re-seed there if PROPFIND/app disagree)", flush=True)
    return get()
def get():
    cu = nc_client(PORT); out = {}
    for folder in [".ParityTrip","ParityTrip"]:
        code, txt = dav(cu,"PROPFIND",_davroot(cu)+folder+"/",b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getetag/></d:prop></d:propfind>",depth=1)
        out[folder] = {"code": code, "hrefs": hrefs(txt)}
    print("lespas40 folders", out, flush=True)
    href_all = [h for v in out.values() for h in v["hrefs"]]
    return {"photo_A_present": any("photo-A" in h for h in href_all),
            "photo_B_present": any("photo-B" in h for h in href_all)}
def lespas_setup(tag):
    # 51294259612: welcome host field carries an https:// prefix
    # ("Touch prefix to toggle unsecure HTTP"); generic setup typed
    # the full http:// URL into it and no advance button existed.
    r = dump(tag + "-lespas0"); print("LESPAS SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    for lab in ("https://", "https"):
        if exact_nodes(r, lab) or find(r, substr=lab):
            try_tap([], [lab], tag + "-prefix-toggle"); time.sleep(1.5); break
    r = dump(tag + "-lespas-prefix"); print("LESPAS PREFIX UI", texts(r), flush=True)
    set_field(["host", "server", "url"], ["Host", "Server", "Address"],
              f"10.0.2.2:{PORT}", tag + "-host")
    r = dump(tag + "-lespas-host"); print("LESPAS HOST UI", texts(r), flush=True)
    flat = " ".join((n.get("text") or "") for n in nodes(r))
    if "https://10.0.2.2" in flat or "http://http" in flat:
        raise RuntimeError(f"lespas setup gate: scheme duplication/prefix not toggled ui={texts(r)}")
    # 51297443023: try_tap "Next" substring-matched "Nextcloud" in the
    # welcome prose and never submitted. Exact labels only, else IME enter
    # while host field focused (do not hide_kb first).
    r = dump(tag + "-host-submit-probe")
    submitted = False
    for lab in ("Next", "Continue", "Connect", "Log in", "Login", "Grant access"):
        if exact_nodes(r, lab):
            try_tap([], [lab], tag + "-host-next"); submitted = True; break
    if not submitted:
        # refocus host field then enter
        try_tap(["host"], [], tag + "-host-refocus"); time.sleep(1)
        adb("shell", "input", "keyevent", "KEYCODE_ENTER")
    time.sleep(6)
    # Nextcloud WebView login/grant chain
    for step in range(14):
        r = dump(f"{tag}-lespas-login{step}"); r = dismiss_dialogs(r, tag)
        print("LESPAS LOGIN UI", step, texts(r), flush=True)
        if exact_nodes(r, "Grant access"):
            try_tap([], ["Grant access"], tag + "-grant"); time.sleep(4); continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
        if len(edits) >= 2 or exact_nodes(r, "Password"):
            set_field(["username", "user"], ["Username", "User name"], USER, tag + "-user")
            set_field(["password"], ["Password"], PASS, tag + "-pass")
            hide_kb()
            try_tap([], ["Log in", "Login"], tag + "-login-submit")
            time.sleep(6); continue
        if exact_nodes(r, "Log in") or exact_nodes(r, "Login"):
            try_tap([], ["Log in", "Login"], tag + "-login-entry")
            time.sleep(5); continue
        if exact_nodes(r, "Accept & continue"):
            try_tap([], ["Accept & continue"], tag + "-chrome"); time.sleep(4); continue
        if not texts(r):
            time.sleep(5); continue
        if exact_nodes(r, "Welcome to Les Pas!"):
            # still on host form: submit again via enter
            try_tap(["host"], [], tag + "-host-refocus2"); time.sleep(1)
            adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(6); continue
        break
    r = dump(tag + "-lespas-ready"); print("LESPAS READY UI", texts(r), flush=True)
    if exact_nodes(r, "Welcome to Les Pas!"):
        raise RuntimeError(f"lespas setup gate: still on welcome/host ui={texts(r)}")
def _seed_visible_b():
    import base64 as _b64
    _jpg = _b64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
    cu = nc_client(PORT)
    print("mkcol visible", dav(cu,"MKCOL",_davroot(cu)+"ParityTrip/")[0], flush=True)
    print("put B", dav(cu,"PUT",_davroot(cu)+"ParityTrip/photo-B.jpg",_jpg+b"PARITY-B",ctype="image/jpeg")[0], flush=True)
    print("mid get", get(), flush=True)

def do_task(tag, second=False):
    time.sleep(6); dump(tag+"-albums")
    # 51310416551: Unhide greyed - dot-folder seed not recognised as hidden.
    # Hide the visible album in-app first (renames to .ParityTrip), then
    # seed a same-named visible album with photo B, refresh, unhide.
    long_press_text("ParityTrip", tag+"-album-lp"); time.sleep(2)
    r = dump(tag+"-album-menu"); print("ALBUM MENU", texts(r), flush=True)
    tap_any([], ["Hide"], tag+"-hide"); time.sleep(5); dump(tag+"-hidden")
    print("after hide", get(), flush=True)
    _seed_visible_b()
    swipe("down", tag+"-refresh1"); time.sleep(6); dump(tag+"-albums2")
    try_tap([], ["More options"], tag+"-more"); time.sleep(2)
    r = dump(tag+"-menu"); print("MENU", texts(r), flush=True)
    tap_any([], ["Unhide"], tag+"-unhide-menu"); time.sleep(3)
    r = dump(tag+"-hidden-shown"); print("HIDDEN SHOWN", texts(r), flush=True)
    if exact_nodes(r, "Camera Roll"):
        back(); time.sleep(3); r = dump(tag+"-hidden-back"); print("HIDDEN BACK", texts(r), flush=True)
    dump(tag+"-before-save")
    # select hidden album if listed, then confirm unhide
    titles = [n for n in nodes(r) if (n.get("resource-id") or "").endswith(":id/title")]
    print("titles", [(n.get("text"), n.get("bounds")) for n in titles], flush=True)
    if len(titles) >= 2:
        tap_node(titles[-1]); time.sleep(2); dump(tag+"-hidden-selected")
    elif titles:
        tap_node(titles[0]); time.sleep(2); dump(tag+"-hidden-selected")
    try_tap([], ["Unhide", "OK", "Confirm", "Yes", "Show"], tag+"-confirm"); time.sleep(5)
    dump(tag+"-after-save")
    swipe("down", tag+"-refresh"); time.sleep(5); dump(tag+"-synced")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    lespas_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
