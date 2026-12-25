#!/usr/bin/env python3
"""nextcloud-5416: creating Grüße file saves gr??e on server (encoding) (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from nc_common import nc_client, ensure_user, enable_app, dav, hrefs, companion_login
PORT, PKG = 12905, "com.nextcloud.client"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def seed():
    c = nc_client(PORT, "parityadmin"); ensure_user(c, USER); cu = nc_client(PORT)
    code, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:getetag/></d:prop></d:propfind>", depth=1)
    for h in hrefs(txt):
        if "gr" in h.lower() and (h.endswith(".md") or h.endswith(".txt") or "%3F" in h):
            print("delete prior", h, cu.req("DELETE", h)[0], flush=True)
    return get()
def get():
    cu = nc_client(PORT)
    code, txt = dav(cu, "PROPFIND", f"/remote.php/dav/files/{USER}/", b"<?xml version=\"1.0\"?><d:propfind xmlns:d=\"DAV:\"><d:prop><d:displayname/></d:prop></d:propfind>", depth=1)
    names = re.findall(r"<d:displayname>([^<]*)</d:displayname>", txt)
    import urllib.parse
    href_names = [urllib.parse.unquote(h.rstrip("/").split("/")[-1]) for h in hrefs(txt)]
    print("files", code, names, href_names, flush=True)
    cand = [n for n in (names + href_names) if n.lower().startswith("gr") and n.lower().endswith((".md", ".txt"))]
    return {"filename": cand[0].lower() if cand else None}
def do_task(tag, second=False):
    tap_any(["fab","add"], ["New", "Add", "+"], tag+"-fab"); time.sleep(2)
    r = dump(tag+"-create-menu")
    # 51755012937: FAB triggered media permission, dismiss closed
    # menu. Re-tap FAB if create menu absent.
    if not exact_nodes(r, "text document"):
        tap_any(["fab","add"], ["New", "Add", "+"], tag+"-fab2"); time.sleep(2)
        dump(tag+"-create-menu2")
    # 51297435342 menu: Upload files/content/camera, Create new folder,
    # "text document" (creator_name). Tap that exact row.
    tap_any([], ["text document", "New file", "Create file", "New text file"], tag+"-new-file"); time.sleep(2); dump(tag+"-name-form")
    # unicode typing explore-lock: adb input text may drop ü/ß; dump shows field, never self-correct silently
    # 51301597476: dialog EditText rid=filename prefilled ".md";
    # generic set_field checked a different field ("Filename").
    r = dump(tag+"-name-form2"); print("NAME FORM", texts(r), flush=True)
    hits = find(r, rid="filename")
    if hits:
        tap_node(hits[0]); time.sleep(1.5); clear_field()
        # 51322593631: adb input text dropped ü (ß worked) -> Grße.md.
        # Try clipboard paste for the full name first, verify field,
        # fall back to chunk typing and print exactly what landed.
        pasted = False
        for cmd in [["shell","input","keyboard","text","Grüße.md"],
                    ["shell","cmd","input","text","Grüße.md"]]:
            try:
                clear_field()
                rr = adb(*cmd)
                print("unicode type try", cmd[1:3], rr.stdout, rr.stderr, flush=True)
                time.sleep(1.5)
                rr = dump(tag+"-unicode-try"); print("UNICODE TRY", texts(rr), flush=True)
                if any((n.get("text") or "") == "Grüße.md" for n in nodes(rr)):
                    pasted = True; break
            except Exception as e:
                print("unicode type miss", e, flush=True)
        try:
            if pasted: raise RuntimeError("already typed")
            clear_field()
            rr = adb("shell", "cmd", "clipboard", "set", "-t", "text/plain", "Grüße.md")
            print("clipboard set", rr.stdout, rr.stderr, flush=True)
            adb("shell", "input", "keyevent", "KEYCODE_PASTE"); time.sleep(1.5)
            rr = dump(tag+"-pasted"); print("PASTED", texts(rr), flush=True)
            pasted = any((n.get("text") or "") == "Grüße.md" for n in nodes(rr))
        except Exception as e:
            print("clipboard paste miss", e, flush=True)
            if pasted:
                pass
        if not pasted:
            # Long-press U on Gboard for ü popup
            clear_field(); type_value("Gr"); time.sleep(1)
            adb("shell","input","swipe","702","1725","702","1725","900"); time.sleep(2)
            rr = dump(tag+"-u-longpress"); print("U LONGPRESS", texts(rr), flush=True)
            if not try_tap([], ["ü"], tag+"-u-umlaut"):
                print("no ü popup node, tap above u key", flush=True)
                adb("shell","input","tap","702","1600")
            time.sleep(1.5)
            rr = dump(tag+"-u-after"); print("U AFTER", texts(rr), flush=True)
            if any("Grü" in (n.get("text") or "") for n in nodes(rr)):
                type_value("ße.md"); pasted = True
        if not pasted:
            clear_field()
            for chunk in ["Gr", "ü", "ß", "e.md"]:
                type_value(chunk); time.sleep(1)
                rr = dump(tag+"-chunk"); print("CHUNK", chunk, texts(rr), flush=True)
    else:
        set_field(["filename"], ["Filename"], "Grüße.md", tag+"-name")
    r = dump(tag+"-name-typed2"); print("NAME TYPED", texts(r), flush=True)
    dump(tag+"-name-typed")
    dump(tag+"-before-save")
    # 51322593631: tapping "Empty file" text + Enter created nothing.
    # Template row click is the create action: tap thumbnail/row centre.
    r = dump(tag+"-template-probe"); print("TEMPLATE UI", texts(r), flush=True)
    hide_kb(); time.sleep(1.5)
    r = dump(tag+"-template-fresh"); print("TEMPLATE FRESH", texts(r), flush=True)
    thumbs = find(r, rid="thumbnail")
    if thumbs:
        tap_node(thumbs[0]); time.sleep(2)
        r = dump(tag+"-template-tapped"); print("TEMPLATE TAPPED", texts(r), flush=True)
        if exact_nodes(r, "Select template"):
            adb("shell","input","tap","304","1250"); time.sleep(2)
            r = dump(tag+"-template-nametap"); print("TEMPLATE NAMETAP", texts(r), flush=True)
        if exact_nodes(r, "Select template"):
            adb("shell","input","tap","540","1143"); time.sleep(2)
            dump(tag+"-template-midtap")
            adb("shell","input","keyevent","KEYCODE_ENTER"); time.sleep(3)
            dump(tag+"-template-enter")
    else:
        try_tap([], ["Empty file"], tag+"-type")
    time.sleep(3); r = dump(tag+"-type-picked"); print("AFTER TEMPLATE TAP", texts(r), flush=True)
    if exact_nodes(r, "Select template"):
        # Still in dialog: hide keyboard, look for a Create/OK button,
        # else tap the row area above the filename field.
        hide_kb(); time.sleep(1.5)
        r = dump(tag+"-template-probe2"); print("TEMPLATE UI2", texts(r), flush=True)
        if not try_tap([], ["Create", "Save", "Done", "OK"], tag+"-create"):
            adb("shell", "input", "tap", "540", "770"); time.sleep(2)
            r = dump(tag+"-template-rowtap"); print("AFTER ROW TAP", texts(r), flush=True)
        if exact_nodes(r, "Select template"):
            adb("shell","input","keyevent","KEYCODE_ENTER")
    time.sleep(5); dump(tag+"-after-save")
    try_tap([], ["OK", "Close"], tag+"-dismiss-error"); time.sleep(2); dump(tag+"-list")

def nc5416_setup(tag):
    # 51736909832: "Test server connection" is content-desc only;
    # shared setup exact-text advance never tapped it, creds never
    # appeared. Fill server, tap desc node, then SSO chain.
    r = dump(tag+"-nc0"); print("NC SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    # 51741441693: What's-new screen, Log in button first; set_field
    # wandered into Chrome. Tap login rid, then server form.
    if find(r, rid="login") or exact_nodes(r, "Log in"):
        try_tap(["login"], ["Log in"], tag+"-whatsnew-login"); time.sleep(4)
        r = dump(tag+"-nc-after-whatsnew"); print("NC AFTER WHATSNEW", texts(r), flush=True)
        if exact_nodes(r, "Accept & continue"):
            try_tap([], ["Accept & continue"], tag+"-chrome-accept"); time.sleep(4)
    set_field(["server","url","host","address"],
              ["Server address","Server URL","Server","URL","Host","Address"],
              APP_URL, tag+"-server")
    # no hide_kb: Back navigates to What's-new (51744536558)
    time.sleep(1.5)
    r = dump(tag+"-nc-server-filled"); print("NC SERVER FILLED", texts(r), flush=True)
    tapped = False
    for n in nodes(r):
        if (n.get("content-desc") or "") == "Test server connection":
            tap_node(n); tapped = True; break
    if not tapped:
        try_tap([], ["Test server connection","Next","Continue","Log in"], tag+"-test-conn")
    time.sleep(6)
    for step in range(14):
        # no dismiss_dialogs: it backs out of Chrome login flow
        # (51749129356 login0 [] -> What's-new)
        r = dump(f"{tag}-nc-login{step}")
        print("NC LOGIN UI", step, texts(r), flush=True)
        if exact_nodes(r, "Grant access"):
            try_tap([], ["Grant access"], tag+"-grant"); time.sleep(5); continue
        edits = [n for n in nodes(r) if "EditText" in n.get("class","")]
        if len(edits) >= 2 or exact_nodes(r, "Password"):
            set_field(["username","user"], ["Username","User name"], USER, tag+"-user")
            set_field(["password"], ["Password"], PASS, tag+"-pass")
            hide_kb()
            try_tap([], ["Log in","Login"], tag+"-login-submit")
            time.sleep(6); continue
        if exact_nodes(r, "Log in") or exact_nodes(r, "Login"):
            try_tap([], ["Log in","Login"], tag+"-login-entry"); time.sleep(5); continue
        if exact_nodes(r, "Accept & continue"):
            try_tap([], ["Accept & continue"], tag+"-chrome"); time.sleep(4); continue
        if not texts(r):
            time.sleep(5); continue
        break
    r = dump(tag+"-nc-ready"); print("NC READY UI", texts(r), flush=True)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    nc5416_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
