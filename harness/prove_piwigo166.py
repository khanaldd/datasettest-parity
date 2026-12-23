#!/usr/bin/env python3
"""piwigo-166: app upload strips EXIF metadata, web keeps it (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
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
PORT, PKG = 12916, "com.piwigo.piwigo_ng"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

_client = None
def _login(c):
    code, out = c.req("POST", "/ws.php?format=json", {"method": "pwg.session.login", "username": USER, "password": PASS}, form=True)
    ok = '"stat":"ok"' in out.replace(" ", "") or '"stat": "ok"' in out
    print("piwigo login", code, "ok" if ok else str(out)[:300], flush=True)
    return ok
def _install(c):
    # 51294318982/51294326482: server sat on the web installer, every
    # ws.php call returned installer HTML. DB password is PARITY_PASS
    # (compose MYSQL_PASSWORD=${PARITY_PASS:-...}); admin = parity/PASS.
    form = {"language": "en_UK", "dbhost": "db", "dbuser": "piwigo",
            "dbpasswd": PASS, "dbname": "piwigo", "prefix": "piwigo_",
            "admin_name": USER, "admin_pass1": PASS, "admin_pass2": PASS,
            "admin_mail": "parity@example.invalid",
            "install": "Start installation"}
    code, out = c.req("POST", "/install.php?language=en_UK", form, form=True)
    print("piwigo installer", code, str(out)[:400], flush=True)
def ws_post(c, method, **kw):
    body = {"method": method}; body.update(kw)
    code, d = c.json("POST", "/ws.php?format=json", body, form=True)
    print("ws POST", method, code, str(d)[:500], flush=True); return d
def client():
    global _client
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403))
    for attempt in range(6):
        if _login(c): break
        _install(c); time.sleep(5)
    else:
        raise RuntimeError("seed gate: Piwigo installer/login still failing; do not launch app against uninstalled server")
    _client = c; return c
def ws(c, method, **kw):
    q = "&".join([f"method={method}"] + [f"{k}={v}" for k, v in kw.items()])
    code, d = c.json("GET", f"/ws.php?format=json&{q}")
    print("ws", method, code, str(d)[:700], flush=True); return d
def seed():
    c = client()
    cats = ws(c, "pwg.categories.getList")
    cat_rows = (((cats.get("result") or {}).get("categories")) if isinstance(cats, dict) else None) or []
    if not any(isinstance(r, dict) and r.get("name") == "Parity Album" for r in cat_rows):
        ws_post(c, "pwg.categories.add", name="Parity Album", status="public")
    tags = ws(c, "pwg.tags.getList")
    tag_rows = (((tags.get("result") or {}).get("tags")) if isinstance(tags, dict) else None) or []
    have = {r.get("name") for r in tag_rows if isinstance(r, dict)}
    for t in ("parity-tag-1", "parity-tag-2", "parity-tag-3"):
        if t not in have:
            ws_post(c, "pwg.tags.add", name=t)
    # Empty album hidden in app (51313936451): seed dummy image in album
    try:
        import base64 as _b64
        _jpg=_b64.b64decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCABAAEADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODo1Njc4OTpw//EABQBAQAAAAAAAAAAAAAAAAAAAAD/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCwAA8A/9k=")
        _cats=ws(c,"pwg.categories.getList")
        _rows=((((_cats.get("result") or {}).get("categories")) if isinstance(_cats,dict) else None) or [])
        _cid=next((r.get("id") for r in _rows if isinstance(r,dict) and r.get("name")=="Parity Album"),1)
        _b="----parityseed"
        _body=(f"--{_b}\r\nContent-Disposition: form-data; name=\"method\"\r\n\r\npwg.images.addSimple\r\n--{_b}\r\nContent-Disposition: form-data; name=\"category\"\r\n\r\n{_cid}\r\n--{_b}\r\nContent-Disposition: form-data; name=\"name\"\r\n\r\nSeed Dummy\r\n--{_b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"seed.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n").encode()+_jpg+(f"\r\n--{_b}--\r\n").encode()
        print("seed dummy image",c.req("POST","/ws.php?format=json",_body,{"Content-Type":f"multipart/form-data; boundary={_b}"})[0],flush=True)
    except Exception as e: print("seed dummy miss",e,flush=True)
    d = ws(c, "pwg.images.search", query="Parity")
    imgs = (((d.get("result") or {}).get("images")) if isinstance(d, dict) else None) or []
    for im in imgs:
        if isinstance(im, dict) and im.get("id"):
            ws_post(c, "pwg.images.delete", image_id=im["id"])
    return get()
def get():
    c = client()
    # Empty album hidden in app (51313936451): seed dummy image in album
    try:
        import base64 as _b64
        _jpg=_b64.b64decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCABAAEADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODo1Njc4OTpw//EABQBAQAAAAAAAAAAAAAAAAAAAAD/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCwAA8A/9k=")
        _cats=ws(c,"pwg.categories.getList")
        _rows=((((_cats.get("result") or {}).get("categories")) if isinstance(_cats,dict) else None) or [])
        _cid=next((r.get("id") for r in _rows if isinstance(r,dict) and r.get("name")=="Parity Album"),1)
        _b="----parityseed"
        _body=(f"--{_b}\r\nContent-Disposition: form-data; name=\"method\"\r\n\r\npwg.images.addSimple\r\n--{_b}\r\nContent-Disposition: form-data; name=\"category\"\r\n\r\n{_cid}\r\n--{_b}\r\nContent-Disposition: form-data; name=\"name\"\r\n\r\nSeed Dummy\r\n--{_b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"seed.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n").encode()+_jpg+(f"\r\n--{_b}--\r\n").encode()
        print("seed dummy image",c.req("POST","/ws.php?format=json",_body,{"Content-Type":f"multipart/form-data; boundary={_b}"})[0],flush=True)
    except Exception as e: print("seed dummy miss",e,flush=True)
    d = ws(c, "pwg.images.search", query="Parity")
    imgs = (((d.get("result") or {}).get("images")) if isinstance(d, dict) else None) or []
    out = []
    for im in imgs if isinstance(imgs, list) else []:
        info = ws(c, "pwg.images.getInfo", image_id=im.get("id"))
        out.append({"id": im.get("id"), "info": str(info)[:1500]})
    print("piwigo parity images", out, flush=True)
    if not out: return {"metadata": "missing/default"}
    info = out[-1]["info"]
    ok = ("2023-05-17" in info or "2023:05:17" in info) and ("51.5" in info or "latitude" in info.lower())
    return {"metadata": "seeded EXIF DateTimeOriginal+GPS" if ok else "missing/default"}
def do_task(tag, second=False):
    import base64, tempfile
    jpg = base64.b64decode("/9j/4AAQSkZJRgABAQAAAQABAAD/4QEMRXhpZgAASUkqAAgAAAAFAA8BAgAKAAAAqgAAABABAgAMAAAAtAAAADIBAgAUAAAAwAAAAGmHBAABAAAASgAAACWIBAABAAAAaAAAAAAAAAACAAOQAgAUAAAAwAAAAASQAgAUAAAAwAAAAAAAAAAFAAAAAQAEAAAAAgMAAAEAAgACAAAATgAAAAIABQADAAAA1AAAAAMAAgACAAAARQAAAAQABQADAAAA7AAAAAAAAABQYXJpdHlDYW0AUGFyaXR5TW9kZWwAMjAyMzowNToxNyAxMjozNDo1NgAzAAAAAQAAAB4AAAABAAAAAAAAAAEAAAAAAAAAAQAAAAcAAAABAAAAHgAAAAEAAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCABAAEADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDkKKKK8U/TAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigD//Z")
    fn = "parity-piwigo.jpg"
    tmp = os.path.join(tempfile.gettempdir(), fn); open(tmp, "wb").write(jpg)
    print("push fixture", adb("push", tmp, f"/sdcard/DCIM/{fn}").stdout, flush=True)
    print("fixture: EXIF DateTimeOriginal 2023:05:17 12:34:56 GPS 51.5,0.125 ParityCam", flush=True)
    for _i in range(3):
        r = dump(tag + f"-albums-probe{_i}"); print("ALBUMS UI", texts(r), flush=True)
        if any("Parity Album" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
            break
        swipe("down", tag + f"-albums-refresh{_i}"); time.sleep(4)
    r=dump(tag+"-albums-final"); print("ALBUMS FINAL",texts(r),flush=True)
    if any("Parity Album" in ((n.get("text") or "")+(n.get("content-desc") or "")) for n in nodes(r)):
        tap_any([], ["Parity Album"], tag+"-album"); time.sleep(3); dump(tag+"-album-open")
    if not try_tap(["add","fab","upload"], ["Upload", "Add photo", "+"], tag+"-upload-entry"):
        # 51313936451: Albums screen has gear + overflow (top-right);
        # upload/create-album lives in overflow menu.
        adb("shell","input","tap","1010","200"); time.sleep(2)
        r=dump(tag+"-overflow"); print("OVERFLOW",texts(r),flush=True)
        tap_any([], ["Upload","Add photos","Add photo","Create album","New album","Add album"], tag+"-overflow-pick")
    time.sleep(2); dump(tag+"-upload-menu")
    tap_any([], ["Upload from gallery", "Gallery", "Choose photo"], tag+"-gallery"); time.sleep(3); dump(tag+"-picker")
    tap_any([], [fn, "parity-piwigo"], tag+"-pick-photo"); time.sleep(3); dump(tag+"-upload-form")
    set_field(["name","title"], ["Name", "Title"], "Parity Piwigo 12916", tag+"-name")
    set_field(["author"], ["Author"], "Parity Author", tag+"-author")
    try: set_field(["description"], ["Description"], "Parity description", tag+"-desc"); hide_kb()
    except Exception as e: print("desc miss", e, flush=True)
    tap_any([], ["Tags", "Add tags"], tag+"-tags"); time.sleep(2); dump(tag+"-tags-picker")
    for t in ['parity-tag-1']:
        try_tap([], [t], tag+"-pick-"+t); time.sleep(1)
    try_tap([], ["Confirm", "Done", "OK"], tag+"-tags-confirm"); time.sleep(2); dump(tag+"-form-filled")
    dump(tag+"-before-save")
    tap_any(["upload","save"], ["Upload", "Save", "Submit"], tag+"-upload"); time.sleep(10); dump(tag+"-after-save")

def piwigo_setup(tag):
    """51307853013: 3 unlabeled EditTexts server/user/pass; generic
    label fallback overwrote server field thrice. Protocol selector
    desc 'https://\nhttp' left of server field: choose http, server
    value without scheme."""
    r = dump(tag + "-login-probe"); print("PIWIGO LOGIN UI", texts(r), flush=True)
    proto = [n for n in nodes(r) if "https://" in (n.get("content-desc") or "")]
    if proto:
        tap_node(proto[0]); time.sleep(1.5)
        r = dump(tag + "-proto"); print("PROTO UI", texts(r), flush=True)
        hit = [n for n in nodes(r) if (n.get("text") or "") in ("http://", "http")
               or (n.get("content-desc") or "") in ("http://", "http")]
        if hit:
            tap_node(hit[0]); time.sleep(1.5)
        # else: tapping selector already toggled https->http
        # (51309784655 desc changed); back() exited to launcher
    r = dump(tag + "-login-fields")
    edits = [n for n in nodes(r) if "EditText" in n.get("class", "")]
    edits.sort(key=lambda n: center(n)[1])
    print("piwigo edits", len(edits), flush=True)
    vals = [APP_URL.replace("http://", "").replace("https://", ""), USER, PASS]
    for node, val, nm in zip(edits, vals, ["server", "user", "pass"]):
        tap_node(node); time.sleep(0.8); clear_field()
        adb("shell", "input", "text", val); time.sleep(0.8)
        dump(tag + "-" + nm + "-positional")
    hide_kb(); time.sleep(1); dump(tag + "-before-save-login")
    tap_any([], ["Login", "Log in", "Sign in"], tag + "-submit")
    time.sleep(6)
    for i in range(4):
        r = dump(tag + f"-after-setup{i}"); print("AFTER SETUP", texts(r), flush=True)
        r2 = _common.dismiss_dialogs(r, tag)
        if r2 is not r:
            time.sleep(2); continue
        break

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    piwigo_setup(tag)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
