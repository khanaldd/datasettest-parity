#!/usr/bin/env python3
"""keepit-22 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B ~7 actions.
Bug: paste 3-line text into checklist item -> 1 item with breaks. Right: 3
items. Seed: register made-up user (API discovery printed; JWT in memory),
delete prior 'Parity Groceries 22' list. Clipboard seeded via adb cmd
clipboard if available else appops/input gate (explore).
Check: API discovery GET lists/notes, count items (endpoint explore-lock)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
from teamB_common import dismiss_anr, tap_exact, flat

PORT = 12605
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE = "Parity Groceries 22"
LINES = ["1 yellow onion", "2 cloves garlic", "1 15oz. can petite diced tomatoes"]
_token = None

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403))
    return c

EMAIL = f"{USER}@example.com"
KPASS = "Parity-madeup-pass-123"
def token():
    global _token
    # token TTL 15min: cache max 10min (51779346514 login rate-limit)
    if _token and time.time()-globals().get('_token_ts',0)<600: return _token
    _token=None
    c = client()
    for path, body in [("/api/auth/register", {"email": EMAIL, "password": KPASS, "displayName": USER}),
                       ("/api/auth/login", {"email": EMAIL, "password": KPASS})]:
        code, out = c.json("POST", path, body)
        print("auth attempt", path, code, list(out) if isinstance(out, dict) else type(out), flush=True)
        if isinstance(out, dict):
            _token = out.get("accessToken") or out.get("token") or out.get("jwt")
            if _token: break
    globals()['_token_ts']=time.time()
    if not _token:
        raise RuntimeError("keepit seed gate: no JWT from /api/auth/register|login (email shape)")
    return _token

def auth_client():
    c = client()
    t = token()
    if t: c.headers["Authorization"] = f"Bearer {t}"
    return c

def discover(c):
    code, out = c.json("GET", "/api/notes")
    print("discover /api/notes", code, str(out)[:800], flush=True)
    return "/api/notes", out

def seed():
    c = auth_client(); path, out = discover(c)
    # delete prior same-title via discovered collection if shape allows
    if isinstance(out, list):
        for item in out:
            if isinstance(item, dict) and TITLE in str(item.get("title", "")):
                print("delete prior", c.req("DELETE",
                      f"{path}/{item.get('id')}")[0], flush=True)
    return _get_once()

def get():
    # 51754050366 fixed-2: UI had 3 items, server raw None (sync lag).
    for _try in range(24):
        out = _get_once()
        if out["checklist_items"] is not None: return out
        time.sleep(5)
    return out
def _get_once():
    c = auth_client(); path, out = discover(c)
    found = None
    if isinstance(out, list):
        found = next((x for x in out if isinstance(x, dict)
                      and TITLE in str(x.get("title", ""))), None)
    print("checklist raw", str(found)[:1200], flush=True)
    items = None
    if isinstance(found, dict):
        for k in ("checklistItems", "items", "entries"):
            if isinstance(found.get(k), list):
                items = [i.get("text") or i.get("content") or str(i)
                         for i in found[k]]
    print("keepit items", items, flush=True)
    return {"checklist_items": len(items) if items is not None else None}

def set_clipboard(tag):
    text = "\\n".join(LINES)
    r = adb("shell", "cmd", "clipboard", "set", "-t", "text/plain", text)
    print("clipboard set", r.stdout, r.stderr, flush=True)
    dump(tag + "-clipboard-probe")

def login_keepit(tag):
    # 51737004908: generic set_field typed all values into first
    # EditText (labels unassociated). Tap EditTexts in y order.
    import re as _re
    for i,(val,label) in enumerate([(APP_URL,"server"),(EMAIL,"email"),(KPASS,"pass")]):
        r=dump(tag+f"-login-{label}")
        edits=[n for n in nodes(r) if "EditText" in n.get("class","")]
        def _y(n):
            m=_re.match(r"\[(\d+),(\d+)\]",n.get("bounds") or ""); return int(m.group(2)) if m else 0
        edits.sort(key=_y); print("login edits",label,[(e.get("text"),e.get("bounds")) for e in edits],flush=True)
        tap_node(edits[i]); time.sleep(1); clear_field(); type_value(val); time.sleep(1)
        dump(tag+f"-login-{label}-typed")
    hide_kb(); time.sleep(1)
    tap_any([], ["Sign in"], tag+"-signin"); time.sleep(6); dump(tag+"-after-signin")

def do_task(tag, second=False):
    # 51745812523: New note -> Switch to checklist works, title ok, but
    # cmd clipboard unavailable and List item not focused -> 0 items.
    # Genuine paste route: type 3 lines in note body, select-all+copy,
    # delete body, switch to checklist, tap List item, long-press Paste.
    if not try_tap(["New note"], ["New note", "New checklist"], tag + "-new"):
        adb("shell","input","tap","964","2220"); time.sleep(2)
    time.sleep(2); r=dump(tag + "-form"); print("KEEPIT FORM",texts(r),flush=True)
    if not second:
        set_field(["title", "name"], ["Title", "Name"], TITLE, tag + "-title")
    # body field
    if not try_tap([], ["Take a note"], tag + "-body"):
        adb("shell","input","tap","300","516"); time.sleep(1)
    time.sleep(1)
    for i,line in enumerate(LINES):
        type_value(line); time.sleep(0.5)
        if i < len(LINES)-1:
            adb("shell","input","keyevent","KEYCODE_ENTER"); time.sleep(0.5)
    time.sleep(1); r=dump(tag+"-body-typed"); print("KEEPIT BODY",texts(r),flush=True)
    # 51747693155: no selection toolbar in dump; KEYCODE_COPY copied
    # selected word only. Use Ctrl+A keycombination + COPY keyevent.
    adb("shell","input","keycombination","113","29"); time.sleep(1)
    r=dump(tag+"-selected"); print("KEEPIT SEL",texts(r),flush=True)
    adb("shell","input","keyevent","KEYCODE_COPY"); time.sleep(1)
    r=dump(tag+"-copied"); print("KEEPIT COPIED",texts(r),flush=True)
    # delete body text so switch-to-checklist cannot convert lines
    adb("shell","input","keycombination","113","29"); time.sleep(0.5)
    adb("shell","input","keyevent","KEYCODE_DEL"); time.sleep(1)
    r=dump(tag+"-body-cleared"); print("KEEPIT CLEARED",texts(r),flush=True)
    hide_kb(); time.sleep(1)
    if not try_tap([], ["Switch to checklist"], tag + "-type-checklist"):
        try_tap([], ["Checklist"], tag + "-type-checklist2")
    time.sleep(1.5); r=dump(tag + "-form2"); print("KEEPIT FORM2",texts(r),flush=True)
    # tap first List item to focus
    if not try_tap([], ["List item"], tag + "-item-focus"):
        adb("shell","input","tap","300","516"); time.sleep(1)
    time.sleep(1); r=dump(tag+"-item-focused"); print("KEEPIT ITEMFOCUS",texts(r),flush=True)
    # long-press item field -> Paste
    adb("shell","input","swipe","300","516","300","516","900"); time.sleep(1.5)
    r=dump(tag+"-paste-menu"); print("KEEPIT PASTEMENU",texts(r),flush=True)
    if not try_tap([], ["Paste"], tag + "-paste"):
        adb("shell", "input", "keyevent", "KEYCODE_PASTE"); time.sleep(2)
        dump(tag + "-paste-keyevent")
    time.sleep(2); r=dump(tag + "-pasted"); print("KEEPIT PASTED",texts(r),flush=True)
    if second:
        # alt route: title typed after paste (Ctrl+V paste failed 51758622616)
        hide_kb(); time.sleep(1)
        set_field(["title", "name"], ["Title", "Name"], TITLE, tag + "-title")
    hide_kb(); dump(tag + "-before-save2")
    if not try_tap([], ["Save and close"], tag + "-save"):
        tap_any(["save", "done"], ["Save", "Done", "Back"], tag + "-save2")
    time.sleep(3); dump(tag + "-after-save")
    # 51758622616 fixed arms: UI split 3 items but server raw None.
    # Trigger sync: pull-refresh home, reopen, back, refresh again.
    for i in range(3):
        if not try_tap([], ["Refresh"], tag + f"-refresh{i}"):
            adb("shell","input","tap","1006","212")
        time.sleep(5); dump(tag + f"-refreshed{i}")
    try_tap([], [TITLE], tag + "-reopen"); time.sleep(3); dump(tag + "-reopened")
    adb("shell","input","keyevent","KEYCODE_BACK"); time.sleep(3)
    if not try_tap([], ["Refresh"], tag + "-refresh-final"):
        adb("shell","input","tap","1006","212")
    time.sleep(6)
    dump(tag + "-home-final")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "org.hyperstarit.keepitapp")
    adb("shell","pm","clear",pkg); time.sleep(2)
    launch(pkg, tag)
    dismiss_anr(tag); login_keepit(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
