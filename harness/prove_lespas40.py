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
def _jpg():
    import base64 as _b64
    return _b64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
def _clean(cu):
    for folder in [".ParityTrip", "ParityTrip"]:
        print("delete prior", folder, dav(cu, "DELETE", _davroot(cu)+folder+"/")[0], flush=True)
def seed_visible_only():
    # 51340162424: hide-first then externally seed visible B: B never
    # entered the app album list (refresh list empty), so fixed
    # 2.4.6 same-name check (mAdapter.currentList) could not see it
    # and fixed also deleted photo B (0/3). Reporter state is visible
    # album in list + hidden same-name album. Seed visible B first;
    # hidden A is seeded mid-task with copied album meta (see below).
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); cu = nc_client(PORT)
    print("mkcol lespas", dav(cu,"MKCOL",f"/remote.php/dav/files/{USER}/lespas/")[0], flush=True)
    _clean(cu)
    print("mkcol ParityTrip", dav(cu,"MKCOL",_davroot(cu)+"ParityTrip/")[0], flush=True)
    print("put photo-A", dav(cu,"PUT",_davroot(cu)+"ParityTrip/photo-A.jpg",_jpg()+b"PARITY-A",ctype="image/jpeg")[0], flush=True)
    return get()
def seed():  # visible only; hidden seeded mid-task + app restart
    return seed_visible_only()
def seed_web():
    # Website oracle: both folders exist, rename .ParityTrip ->
    # ParityTrip must conflict and preserve both photos.
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); cu = nc_client(PORT)
    print("mkcol lespas", dav(cu,"MKCOL",f"/remote.php/dav/files/{USER}/lespas/")[0], flush=True)
    _clean(cu)
    for folder, fn, tagb in [(".ParityTrip","photo-A.jpg",b"PARITY-A"),
                             ("ParityTrip","photo-B.jpg",b"PARITY-B")]:
        print("mkcol", folder, dav(cu,"MKCOL",_davroot(cu)+folder+"/")[0], flush=True)
        print("put", fn, dav(cu,"PUT",_davroot(cu)+folder+"/"+fn,_jpg()+tagb,ctype="image/jpeg")[0], flush=True)
    return get()
def _seed_hidden_a():
    cu = nc_client(PORT)
    print("mkcol .ParityTrip", dav(cu,"MKCOL",_davroot(cu)+".ParityTrip/")[0], flush=True)
    print("put photo-A", dav(cu,"PUT",_davroot(cu)+".ParityTrip/photo-A.jpg",_jpg()+b"PARITY-A",ctype="image/jpeg")[0], flush=True)
    # Album meta files are named by folder fileid (<id>.json,
    # <id>-content.json; visible was 76/77). Copying 76.* into the
    # hidden folder duplicates the visible album id and Unhide
    # stays greyed (51747634616). Name metas by hidden fileids.
    body = (b"<?xml version=\"1.0\"?>"
            b"<d:propfind xmlns:d=\"DAV:\" xmlns:oc=\"http://owncloud.org/ns\">"
            b"<d:prop><oc:fileid/></d:prop></d:propfind>")
    code, txt = dav(cu,"PROPFIND",_davroot(cu)+".ParityTrip/",body,depth=1)
    print("hidden propfind", code, txt[:1500], flush=True)
    pairs = re.findall(r"<d:href>([^<]+)</d:href>.*?<oc:fileid>(\d+)</oc:fileid>", txt, re.S)
    print("hidden fileids", pairs, flush=True)
    folder_id = next((i for h,i in pairs if h.rstrip("/").endswith(".ParityTrip")), None)
    photo_id = next((i for h,i in pairs if "photo-A" in h), None)
    if folder_id:
        import json as _json, time as _t
        content = {"lespas":{"photos":[{"id":str(photo_id or folder_id),
            "name":"photo-A.jpg","stime":int(_t.time()),
            "mime":"image/jpeg","width":1,"height":1}]}}
        meta = {"lespas":{"cover":{"id":str(photo_id or folder_id),
            "filename":"photo-A.jpg","baseline":0,"width":1,"height":1},"sort":0}}
        for name, obj in [(f"{folder_id}-content.json",content),
                          (f"{folder_id}.json",meta)]:
            print("put meta", name, dav(cu,"PUT",_davroot(cu)+".ParityTrip/"+name,
                  _json.dumps(obj).encode(),ctype="application/json")[0], flush=True)
    print("mid get", get(), flush=True)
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
def do_task(tag, second=False):
    time.sleep(6); r = dump(tag+"-albums")
    print("ALBUMS BEFORE HIDDEN SEED", texts(r), flush=True)
    # Genuine reporter route: hide ParityTrip (photo A) in-app,
    # then a new visible ParityTrip (photo B) appears, then Unhide.
    # External hidden folder never recognised (Unhide greyed
    # 51750459278 even with fileid metas + restart).
    r = dump(tag+"-albums-pre-hide"); print("ALBUMS PRE HIDE", texts(r), flush=True)
    card = exact_nodes(r, "ParityTrip")
    if card:
        b = card[0].get("bounds","")
        print("album card", b, flush=True)
        adb("shell","input","swipe","540","600","540","600","1200")
    time.sleep(3); r = dump(tag+"-album-longpress")
    print("ALBUM LONGPRESS", texts(r), flush=True)
    if not try_tap([], ["Hide"], tag+"-hide"):
        # overflow inside album
        if try_tap([], ["ParityTrip"], tag+"-open-for-hide"):
            time.sleep(4); dump(tag+"-album-open-hide")
            try_tap([], ["More options"], tag+"-album-more"); time.sleep(2)
            r = dump(tag+"-album-menu"); print("ALBUM MENU", texts(r), flush=True)
            try_tap([], ["Hide"], tag+"-hide2")
    time.sleep(4); r = dump(tag+"-after-hide"); print("AFTER HIDE", texts(r), flush=True)
    print("after hide get", get(), flush=True)
    # New visible album with photo B (harness seed, disclosed)
    cu = nc_client(PORT)
    print("mkcol visible ParityTrip", dav(cu,"MKCOL",_davroot(cu)+"ParityTrip/")[0], flush=True)
    print("put photo-B", dav(cu,"PUT",_davroot(cu)+"ParityTrip/photo-B.jpg",_jpg()+b"PARITY-B",ctype="image/jpeg")[0], flush=True)
    adb("shell","am","force-stop",PKG); time.sleep(2)
    launch(PKG, tag+"-relaunch"); time.sleep(8)
    r = dump(tag+"-albums-relaunch"); print("ALBUMS RELAUNCH", texts(r), flush=True)
    try_tap([], ["More options"], tag+"-more"); time.sleep(2)
    r = dump(tag+"-menu"); print("MENU", texts(r), flush=True)
    tap_any([], ["Unhide"], tag+"-unhide-menu"); time.sleep(3)
    r = dump(tag+"-hidden-shown"); print("HIDDEN SHOWN", texts(r), flush=True)
    # 51736886636: menu stayed open (Sort by/Settings still shown),
    # hidden rows [] and nothing was unhidden. Tap Unhide row again
    # at its left edge until the menu closes / dialog appears.
    for i in range(3):
        if not exact_nodes(r, "Sort by"):
            break
        un = exact_nodes(r, "Unhide")
        if un:
            b = un[0].get("bounds","")
            print("unhide menu retry", i, b, flush=True)
            adb("shell","input","tap","650","475")
        time.sleep(3)
        r = dump(tag+f"-hidden-shown{i}"); print("HIDDEN SHOWN RETRY", i, texts(r), flush=True)
    dump(tag+"-before-save")
    rows = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("android:id/text1")
            or (n.get("text") or "") in (".ParityTrip", "ParityTrip")]
    print("hidden rows", [(n.get("text"), n.get("bounds"), n.get("enabled"), n.get("checked")) for n in rows], flush=True)
    for row in rows:
        tap_node(row); time.sleep(1.5); dump(tag+"-hidden-selected")
    try_tap([], ["UNHIDE", "Unhide", "OK", "Confirm", "Yes", "Show"], tag+"-confirm"); time.sleep(5)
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
