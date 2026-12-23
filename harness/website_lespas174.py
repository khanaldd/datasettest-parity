#!/usr/bin/env python3
"""lespas-174 Files web upload mtime website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_lespas174 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/apps/files/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=ParityAlbum174"], "album"); pg.wait_for_timeout(2000); dump_dom(pg, "album")
        print("WEB GATE: upload IMG_2024-06-08-12-10-00.jpg with mtime 2024-06-08 12:10 via file chooser (FIXTURE_PATH env); browser lastModified must be seeded mtime", flush=True)
        dump_dom(pg, "before-save")
        import os as _os
        fx = _os.environ.get("FIXTURE_PATH", "")
        if fx:
            pg.set_input_files("input[type=file]", fx); pg.wait_for_timeout(4000)
        else:
            print("FIXTURE_PATH not set: explore only, no upload", flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
