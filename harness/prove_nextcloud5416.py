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
    try:
        print("enable text", enable_app(c, "text"), flush=True)
        # Reporter created .xlsx too (richdocuments template); stock
        # text directEditing rejects buggy gr??e.md 403 clean-block
        # on 18.0.0/18.0.4. Enable richdocuments for xlsx route.
        print("enable richdocuments", enable_app(c, "richdocuments"), flush=True)
    except Exception as e:
        print("enable text miss", e, flush=True)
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
    cand = [n for n in (names + href_names) if n.lower().startswith("gr") and n.lower().endswith((".md", ".txt", ".xlsx"))]
    return {"filename": cand[0].lower() if cand else None}
def do_task(tag, second=False):
    if second:
        # second sensible route: same template create inside Documents
        tap_any([], ["Documents"], tag+"-docs"); time.sleep(3); dump(tag+"-in-docs")
    tap_any(["fab","add"], ["New", "Add", "+"], tag+"-fab"); time.sleep(2)
    r = dump(tag+"-create-menu")
    # 51755012937: FAB triggered media permission, dismiss closed
    # menu. Re-tap FAB if create menu absent.
    if not (exact_nodes(r, "text document") or exact_nodes(r, "Create new text document")):
        tap_any(["fab","add"], ["New", "Add", "+"], tag+"-fab2"); time.sleep(2)
        dump(tag+"-create-menu2")
    # 51297435342 menu: Upload files/content/camera, Create new folder,
    # "text document" (creator_name). Tap that exact row.
    # Reporter xlsx route: scroll menu for spreadsheet creator
    # (richdocuments). Text directEditing clean-blocks buggy 403.
    swipe("up", tag+"-menu-scroll"); time.sleep(1.5)
    r = dump(tag+"-create-menu-scroll"); print("MENU SCROLL", texts(r), flush=True)
    sheet = [lab for lab in ["New spreadsheet", "Create new spreadsheet", "Spreadsheet"] if exact_nodes(r, lab)]
    NAME = "Grüße.xlsx" if sheet else "Grüße.md"
    print("NC5416 ROUTE", sheet, NAME, flush=True)
    if sheet:
        tap_any([], sheet, tag+"-new-file")
    else:
        swipe("down", tag+"-menu-scroll-back"); time.sleep(1)
        tap_any([], ["Create new text document", "New text document", "text document", "New file", "Create file", "New text file"], tag+"-new-file")
    time.sleep(2); dump(tag+"-name-form")
    # unicode typing explore-lock: adb input text may drop ü/ß; dump shows field, never self-correct silently
    # 51301597476: dialog EditText rid=filename prefilled ".md";
    # generic set_field checked a different field ("Filename").
    r = dump(tag+"-name-form2"); print("NAME FORM", texts(r), flush=True)
    hits = find(r, rid="filename")
    def field_val():
        rr = dump(tag+"-field-check")
        for n in nodes(rr):
            if "filename" in (n.get("resource-id") or ""):
                return n.get("text") or ""
        return None
    if hits:
        tap_node(hits[0]); time.sleep(1.5)
        # CONT2F-RETRY: ü dropped by adb input text (51322593631 Grße),
        # long-press u typed "7" then gear opened Gboard Settings
        # (51780036338). Try strategies, verify exact field, never
        # create with a wrong name.
        ok = False
        strategies = []
        def try_strategy(name, fn):
            nonlocal ok
            if ok: return
            clear_field(); fn(); time.sleep(1.2)
            v = field_val(); print("unicode strategy", name, repr(v), flush=True)
            strategies.append((name, v))
            if v == NAME: ok = True
        try_strategy("input-text", lambda: type_value(NAME))
        try_strategy("keyboard-text", lambda: adb("shell","input","keyboard","text",NAME))
        try_strategy("cmd-input-text", lambda: adb("shell","cmd","input","text",NAME))
        def alt_u():
            # 51785069624: ALT+U = dead-key diaeresis (Gr¨ße.md);
            # compose with following u -> ü
            type_value("Gr")
            adb("shell","input","keycombination","57","49"); time.sleep(0.8)  # ALT+U
            type_value("uße" + NAME[5:])
        try_strategy("alt-compose-u", alt_u)
        def chunk():
            for c in ["Gr", "ü", "ß", "e" + NAME[5:]]:
                type_value(c); time.sleep(0.8)
        try_strategy("chunk", chunk)
        if not ok:
            raise RuntimeError(f"unicode gate: filename field never {NAME}, tries={strategies}")
    else:
        set_field(["filename"], ["Filename"], NAME, tag+"-name")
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
        tap_node(thumbs[0]); time.sleep(5)
        rr = dump(tag+"-template-tap-wait"); print("TEMPLATE TAP WAIT", texts(rr), flush=True)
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
    if find(r, substr="Nextcloud crashed"):
        # 51786838876: SecurityException accounts authenticator on
        # fresh install; clear + relaunch once
        print("NC crash recovery: clear+relaunch", flush=True)
        adb("shell","am","force-stop",PKG); adb("shell","pm","clear",PKG)
        time.sleep(2); launch(PKG, tag+"-relaunch"); time.sleep(5)
        r = dump(tag+"-nc0-relaunch"); print("NC SETUP UI R", texts(r), flush=True)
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
        if find(r, rid="hostUrlInput") or exact_nodes(r, "Server address"):
            # 51790066251: back on server form, loop broke to What's-new
            print("NC server form again, refill", flush=True)
            set_field(["server","url","host","address"],
                      ["Server address","Server URL","Server","URL","Host","Address"],
                      APP_URL, tag+"-server2")
            time.sleep(1.5)
            tapped=False
            rr=dump(tag+"-nc-server2-filled")
            for n in nodes(rr):
                if (n.get("content-desc") or "") == "Test server connection":
                    tap_node(n); tapped=True; break
            if not tapped:
                try_tap([], ["Test server connection","Next","Continue","Log in"], tag+"-test-conn2")
            time.sleep(6); continue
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
