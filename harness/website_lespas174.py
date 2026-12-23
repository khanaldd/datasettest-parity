#!/usr/bin/env python3
"""lespas-174 Files web upload mtime website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lespas174 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_generic(pg, USER, PASS, "web-login")
    pg.goto(WEB + "apps/files/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "files")
    if MODE != "explore":
        try_click(pg, ["text=ParityAlbum174"], "album"); pg.wait_for_timeout(2000); dump_dom(pg, "album")
        print("WEB GATE: upload IMG_2024-06-08-12-10-00.jpg with mtime 2024-06-08 12:10 via file chooser (FIXTURE_PATH env); browser lastModified must be seeded mtime", flush=True)
        dump_dom(pg, "before-save")
        import os as _os, base64 as _b64, tempfile as _tf
        fx = _os.path.join(_tf.gettempdir(), "IMG_2024-06-08-12-10-00.jpg")
        open(fx, "wb").write(_b64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q=="))
        import datetime as _dt
        ts = _dt.datetime(2024, 6, 8, 12, 10, tzinfo=_dt.timezone.utc).timestamp()
        _os.utime(fx, (ts, ts))
        try_click(pg, ["button:has-text('New')", "[aria-label*='upload' i]"], "upload-open")
        pg.wait_for_timeout(1500); dump_dom(pg, "upload-menu")
        pg.set_input_files("input[type=file]", fx); pg.wait_for_timeout(6000)
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
