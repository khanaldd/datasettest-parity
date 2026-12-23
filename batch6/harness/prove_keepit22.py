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

PORT = 12605
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
TITLE = "Parity Groceries 22"
LINES = ["1 yellow onion", "2 cloves garlic", "1 15oz. can petite diced tomatoes"]
_token = None

def client():
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403))
    return c

def token():
    global _token
    if _token: return _token
    c = client()
    for path, body in [("/api/auth/register", {"username": USER, "password": PASS,
                                               "email": f"{USER}@example.com"}),
                       ("/api/account/register", {"username": USER, "password": PASS}),
                       ("/api/auth/login", {"username": USER, "password": PASS}),
                       ("/api/account/login", {"username": USER, "password": PASS})]:
        code, out = c.json("POST", path, body)
        print("auth attempt", path, code,
              list(out) if isinstance(out, dict) else type(out), flush=True)
        if isinstance(out, dict):
            _token = out.get("token") or out.get("accessToken") or out.get("jwt")
            if _token: break
    if not _token:
        print("AUTH GATE: no JWT from guessed routes; web/API discovery needed",
              flush=True)
    return _token

def auth_client():
    c = client()
    if token(): c.headers["Authorization"] = f"Bearer {token()}"
    return c

def discover(c):
    for path in ["/api/notes", "/api/lists", "/api/checklists", "/api/items",
                 "/api/notes/all"]:
        code, out = c.json("GET", path)
        print("discover", path, code, str(out)[:500], flush=True)
        if code == 200:
            return path, out
    return None, None

def seed():
    c = auth_client(); path, out = discover(c)
    # delete prior same-title via discovered collection if shape allows
    if isinstance(out, list):
        for item in out:
            if isinstance(item, dict) and TITLE in str(item.get("title", "")):
                print("delete prior", c.req("DELETE",
                      f"{path}/{item.get('id')}")[0], flush=True)
    return get()

def get():
    c = auth_client(); path, out = discover(c)
    found = None
    if isinstance(out, list):
        found = next((x for x in out if isinstance(x, dict)
                      and TITLE in str(x.get("title", ""))), None)
    print("checklist raw", str(found)[:1200], flush=True)
    items = None
    if isinstance(found, dict):
        for k in ("items", "checklistItems", "entries"):
            if isinstance(found.get(k), list):
                items = [i.get("text") or i.get("content") or str(i)
                         for i in found[k]]
    return {"endpoint": path, "items": items,
            "item_count": len(items) if items is not None else None}

def set_clipboard(tag):
    text = "\\n".join(LINES)
    r = adb("shell", "cmd", "clipboard", "set", "-t", "text/plain", text)
    print("clipboard set", r.stdout, r.stderr, flush=True)
    dump(tag + "-clipboard-probe")

def do_task(tag, second=False):
    set_clipboard(tag)
    tap_any(["fab", "add", "create"], ["New", "Add", "Create", "New checklist", "+"],
            tag + "-new"); time.sleep(2); dump(tag + "-form")
    try_tap([], ["Checklist", "List"], tag + "-type-checklist"); time.sleep(1)
    set_field(["title", "name"], ["Title", "Name"], TITLE, tag + "-title")
    # first item field, long-press -> Paste (bug step)
    if not try_tap([], ["Add item", "New item", "Item", "+"], tag + "-add-item"):
        dump(tag + "-no-item-field")
    time.sleep(1.5); dump(tag + "-item-form")
    r = dump(tag + "-before-save"); print("UI paste probe", texts(r), flush=True)
    if not try_tap([], ["Paste"], tag + "-paste"):
        # keyboard clipboard route
        adb("shell", "input", "keyevent", "KEYCODE_PASTE"); time.sleep(2)
        dump(tag + "-paste-keyevent")
    time.sleep(2); dump(tag + "-pasted")
    hide_kb(); dump(tag + "-before-save2")
    tap_any(["save", "done"], ["Save", "Done", "Back"], tag + "-save")
    time.sleep(3); dump(tag + "-after-save")
    try_tap([], [TITLE], tag + "-reopen"); time.sleep(2); dump(tag + "-reopened")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "")
    launch(pkg, tag)
    setup_server_login(tag, APP_URL); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
