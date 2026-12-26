#!/usr/bin/env python3
"""readyou-562: GReader mark-older-than-1-day inverts pre-read A.
Wrong A unread/B read/C unread; right A read/B read/C unread.
Seed via FreshRSS GReader API: quickadd dynamic feed-fixture
(A/B now-2d, C now-30m), pre-mark A read, B/C unread each arm."""
import os, sys, time, json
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
from api import Client, wait_health
PORT = 12706
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"
PKG = 'me.ash.reader'
_c = None
def client():
    global _c
    if _c: return _c
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401, 403, 404))
    code, txt = c.req("POST", "/api/greader.php/accounts/ClientLogin",
                      {"Email": USER, "Passwd": PASS}, form=True)
    print("greader login", code, "Auth=" in str(txt), flush=True)
    if code != 200 or "Auth=" not in str(txt):
        raise RuntimeError(f"freshrss seed gate: ClientLogin {code} {str(txt)[:200]}")
    tok = [ln[5:] for ln in str(txt).splitlines() if ln.startswith("Auth=")][0]
    c.headers["Authorization"] = "GoogleLogin auth=" + tok
    _c = c; return c
def _token(c):
    code, txt = c.req("GET", "/api/greader.php/reader/api/0/token")
    return str(txt).strip()
def _items(c):
    code, d = c.json("GET", "/api/greader.php/reader/api/0/stream/contents/user/-/state/com.google/reading-list?n=50&output=json")
    items = d.get("items", []) if isinstance(d, dict) else []
    out = {}
    for it in items:
        title = it.get("title") or ""
        if title in ("Parity A", "Parity B", "Parity C"):
            cats = it.get("categories") or []
            read = any(str(x).endswith("state/com.google/read") for x in cats)
            out[title[-1]] = {"id": it.get("id"), "read": read, "cats": cats}
    print("greader items", out, flush=True)
    return out
def _edit(c, item_id, add=None, remove=None):
    body = {"i": item_id, "T": _token(c)}
    if add: body["a"] = add
    if remove: body["r"] = remove
    code, txt = c.req("POST", "/api/greader.php/reader/api/0/edit-tag", body, form=True)
    print("edit-tag", code, str(txt)[:200], flush=True)
def backdate_entries():
    """FreshRSS entry id = received microtimestamp; website
    Older-than-one-day filters idMax, so freshly received A/B
    (pubDate 2d ago) are not marked (51745900732). Backdate A/B
    entry id+date to 2d ago, C to 30m ago, in the sqlite DB."""
    import subprocess, time as _t
    ps=subprocess.run(["docker","ps","--filter",f"publish={PORT}",
                       "--format","{{.Names}}"],capture_output=True,text=True)
    names=[n for n in ps.stdout.split() if n]
    print("backdate containers",names,flush=True)
    if not names: return
    now=int(_t.time())
    php=f"""
$db=new PDO('sqlite:/var/www/FreshRSS/data/users/parity/db.sqlite');
$db->setAttribute(PDO::ATTR_ERRMODE,PDO::ERRMODE_EXCEPTION);
foreach($db->query("SELECT id,title,date FROM entry") as $r){{echo $r['id'].' '.$r['title'].' '.$r['date']."\n";}}
$upd=$db->prepare("UPDATE entry SET id=:id, date=:date WHERE title=:title");
foreach([['Parity A',{now-2*86400}],['Parity B',{now-2*86400+60}],['Parity C',{now-1800}]] as $x){{
  $upd->execute([':id'=>$x[1]*1000000,':date'=>$x[1],':title'=>$x[0]]);
  echo $x[0].' rows '.$upd->rowCount()."\n";
}}
"""
    r=subprocess.run(["docker","exec",names[0],"php","-r",php],
                     capture_output=True,text=True)
    print("backdate",r.returncode,r.stdout[-800:],r.stderr[-400:],flush=True)

def seed():
    c = client()
    code, txt = c.req("POST", "/api/greader.php/reader/api/0/subscription/quickadd",
                      {"quickadd": "http://feed-fixture/parity.xml", "T": _token(c)}, form=True)
    print("quickadd", code, str(txt)[:300], flush=True)
    for _ in range(12):
        items = _items(c)
        if len(items) == 3: break
        time.sleep(5)
    if len(items) != 3:
        raise RuntimeError(f"seed gate: Parity A/B/C not in GReader stream: {items}")
    backdate_entries()
    items = _items(c)
    _edit(c, items["A"]["id"], add="user/-/state/com.google/read")
    for k in ("B", "C"):
        _edit(c, items[k]["id"], remove="user/-/state/com.google/read")
    time.sleep(2)
    return get()
def get():
    items = _items(client())
    if len(items) != 3:
        return {"A": "missing", "B": "missing", "C": "missing"}
    out = {k: ("read" if items[k]["read"] else "unread") for k in "ABC"}
    if out == {"A": "unread", "B": "read", "C": "unread"}:
        out["A"] = "unread (inverted)"
    return out
def do_task(tag, second=False):
    for _ci in range(6):  # late account Name dialog
        r = dump(tag + "-pre-task")
        if [n for n in nodes(r) if (n.get("text") or "") == "Confirm"]:
            tap_any([], ["Confirm"], tag + "-name-confirm2")
            time.sleep(6); break
        time.sleep(4)
    # Setup ends in account settings; back out to home feed list.
    # Setup ends in settings; restart app to land on feed page.
    adb("shell", "am", "force-stop", "me.ash.reader"); time.sleep(2)
    adb("shell", "monkey", "-p", "me.ash.reader", "-c",
        "android.intent.category.LAUNCHER", "1"); time.sleep(8)
    r = dump(tag + "-nav-home")
    for _ri in range(3):
        txts = [(n.get("text") or "") for n in nodes(r)]
        if "Parity" in txts or "Parity Feed" in txts:
            break
        try_tap(["Refresh"], [], tag + "-refresh-feeds")
        time.sleep(10); r = dump(tag + "-nav-home2")
    r = dump(tag + "-nav-check")
    if [n for n in nodes(r) if "nexuslauncher" in (n.get("resource-id") or "")]:
        adb("shell","monkey","-p","me.ash.reader","-c","android.intent.category.LAUNCHER","1"); time.sleep(6)
        dump(tag + "-relaunched")
    if not try_tap([], ["Feeds", "Groups", "Subscriptions"], tag + "-feeds"):
        dump(tag + "-home")
    time.sleep(2); dump(tag + "-feeds-open")
    if second:
        # Second route: category/group-level mark-older-than-1-day
        try_tap([], ["Parity"], tag + "-category"); time.sleep(3)
    else:
        tap_any([], ["Parity Feed", "Parity"], tag + "-feed"); time.sleep(3)
    dump(tag + "-feed-open")
    dump(tag + "-before-save")
    if not try_tap([], ["Mark as read", "Mark all as read"], tag + "-mark"):
        tap_any(["more", "menu", "overflow"], ["More options"], tag + "-overflow")
        time.sleep(2); dump(tag + "-menu-open")
        tap_any([], ["Mark as read", "Mark all as read"], tag + "-mark2")
    time.sleep(2); dump(tag + "-mark-options")
    tap_any([], ["Older than one day", "Older than 1 day", "One day",
                 "Older than a day"], tag + "-older")
    time.sleep(4); dump(tag + "-after-save")
    swipe("down", tag + "-refresh"); time.sleep(5); dump(tag + "-refreshed")
def compose_account_setup(tag, url, user, password):
    """ReadYou account form coord taps (51738602266 fields: server
    y~1083, username y~1297, password y~1490; set_field dumps ANR
    51742790292). Hide keyboard between fields so layout shifts
    back before next tap; verify filled dump at end."""
    r = dump(tag + "-account-form"); print("ACCOUNT FORM", texts(r), flush=True)
    lab = [n for n in nodes(r) if (n.get("text") or "") == "Username"]
    uy = center(lab[0])[1] if lab else 1297
    # Tap each label from a fresh dump: keyboard shifts layout
    # -410px (51750225323), tab inserts literal \t in compose.
    for name, lab, val in [("server", "Server URL", url),
                           ("user", "Username", user),
                           ("pass", "Password", password)]:
        r = dump(tag + "-field-" + name)
        hit = [n for n in nodes(r) if (n.get("text") or "") == lab]
        if hit:
            x, y = center(hit[0])
            adb("shell", "input", "tap", "500", str(y + 60))
        else:
            adb("shell", "input", "tap", "500", str(uy - 214))
        time.sleep(1.5)
        adb("shell", "input", "keyevent", "KEYCODE_CTRL_A"); time.sleep(0.4)
        adb("shell", "input", "keyevent", "KEYCODE_DEL"); time.sleep(0.4)
        type_value(val); time.sleep(0.8)
        print("FIELD TYPED", tag, name, len(val), flush=True)
    adb("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(1.5)
    r = dump(tag + "-account-filled"); print("ACCOUNT FILLED", texts(r), flush=True)
    if not try_tap([], ["Add", "Save", "Log in", "Login", "Sign in", "Done"],
                   tag + "-account-add"):
        adb("shell", "input", "tap", "825", "1682")
    for _ci in range(4):  # account Name dialog may lag sync
        time.sleep(6); r = dump(tag + "-account-added")
        if [n for n in nodes(r) if (n.get("text") or "") == "Confirm"]:
            tap_any([], ["Confirm"], tag + "-name-confirm")
            time.sleep(8); dump(tag + "-account-confirmed"); break

def readyou_setup(tag, url, user, password):
    """Welcome terms Agree (51304065653) -> account type -> generic setup."""
    for step in range(18):
        r = dump(tag + f"-welcome{step}"); print("WELCOME", texts(r), flush=True)
        r = _common.dismiss_dialogs(r, tag)
        if [n for n in nodes(r) if "EditText" in n.get("class", "")]:
            break
        acted = False
        for lab in ["Don’t allow", "Don't allow", "Allow", "Agree", "Google Reader", "Add accounts", "Add account", "Self-Hosted", "Services", "Accounts", "Settings", "Next", "Continue", "Sign in", "Log in"]:
            hit = [n for n in nodes(r) if (n.get("text") or "") == lab
                   or (n.get("content-desc") or "") == lab]
            if hit:
                print("readyou onboarding via", lab, flush=True)
                if lab not in ("FreshRSS","Fever","Google Reader","Add accounts","Add account"): tap_node(hit[0])
                else:
                    _x,_y=center(hit[0]); adb("shell","input","tap","700",str(_y))
                time.sleep(2.5); acted = True; break
        if not acted:
            time.sleep(3)
    compose_account_setup(tag, url, user, password)

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    if before != {"A": "read", "B": "unread", "C": "unread"}:
        raise RuntimeError(f"seed gate: want A read B/C unread, got {before}")
    pkg = install_discover(apk, tag, PKG)
    adb("shell","pm","grant",pkg,"android.permission.POST_NOTIFICATIONS")
    launch(pkg, tag)
    readyou_setup(tag, APP_URL + "/api/greader.php", USER, PASS); time.sleep(5)
    dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
