#!/usr/bin/env python3
"""piwigo-166: app upload strips EXIF metadata, web keeps it (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B.
Arms: MODE=explore one buggy arm; full buggy x3/fixed x3/second-route.
Every step dumps UI+screenshot; before-save/after-save around saves.
Made-up accounts only; tokens in memory, never printed."""
import os, sys, time, re, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health
PORT, PKG = 12916, "com.piwigo.piwigo_ng"
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

_client = None
def client():
    global _client
    if _client: return _client
    c = Client(BASE); wait_health(c, "/", want=(200,302,401,403))
    code, out = c.req("POST", "/ws.php?format=json", {"method": "pwg.session.login", "username": USER, "password": PASS}, form=True)
    print("piwigo login", code, str(out)[:300], flush=True)
    print("SEED GATE: Piwigo web installer vs db + made-up admin first (explore); plugin-free for 139, metadata setting ON for 166", flush=True)
    _client = c; return c
def ws(c, method, **kw):
    q = "&".join([f"method={method}"] + [f"{k}={v}" for k, v in kw.items()])
    code, d = c.json("GET", f"/ws.php?format=json&{q}")
    print("ws", method, code, str(d)[:700], flush=True); return d
def seed():
    c = client()
    print("categories", str(ws(c, "pwg.categories.getList"))[:500], flush=True)
    print("tags", str(ws(c, "pwg.tags.getList"))[:500], flush=True)
    # delete prior Parity images (method/ids explore-lock, raw printed)
    d = ws(c, "pwg.images.search", query="Parity")
    return get()
def get():
    c = client()
    d = ws(c, "pwg.images.search", query="Parity")
    imgs = (((d.get("result") or {}).get("images")) if isinstance(d, dict) else None) or []
    out = []
    for im in imgs if isinstance(imgs, list) else []:
        info = ws(c, "pwg.images.getInfo", image_id=im.get("id"))
        out.append({"id": im.get("id"), "info": str(info)[:1500]})
    print("piwigo parity images", out, flush=True); return {"images": out}
def do_task(tag, second=False):
    import base64, tempfile
    jpg = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
    fn = "parity-piwigo.jpg"
    tmp = os.path.join(tempfile.gettempdir(), fn); open(tmp, "wb").write(jpg)
    print("push fixture", adb("push", tmp, f"/sdcard/DCIM/{fn}").stdout, flush=True)
    print("FIXTURE GATE: seeded EXIF DateTimeOriginal+GPS+camera JPEG required (minimal JPEG above is placeholder, replace in explore)", flush=True)
    tap_any([], ["Parity Album", "Albums"], tag+"-album"); time.sleep(3); dump(tag+"-album-open")
    tap_any(["add","fab","upload"], ["Upload", "Add photo", "+"], tag+"-upload-entry"); time.sleep(2); dump(tag+"-upload-menu")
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

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", str(before)[:900], flush=True)
    pkg = install_discover(apk, tag, PKG)
    launch(pkg, tag)
    setup_server_login(tag, APP_URL)
    time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(4)
    after = get(); print(tag, "after", str(after)[:900], flush=True)
    return {"tag": tag, "before": before, "after": after}
if __name__ == "__main__":
    run_main(arm)
