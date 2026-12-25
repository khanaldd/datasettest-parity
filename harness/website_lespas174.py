#!/usr/bin/env python3
"""lespas-174 website: Nextcloud Files upload IMG_2024-06-08-12-10-00.jpg
(mtime 2024-06-08 12:10 UTC) into ParityAlbum174. Expect getlastmodified
2024-06-08T12:10 (browser lastModified preserved)."""
import os, sys, base64, tempfile, datetime
sys.path.insert(0, os.path.dirname(__file__))
from prove_lespas174 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from nc_web_common import dismiss_nc_wizard
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}"
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dismiss_nc_wizard(pg)
    pg.goto(WEB + "/apps/files/?dir=/lespas/ParityAlbum174", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000)
    for i in range(4):
        body = pg.inner_text("body")
        if "collaboration platform" not in body and "What's new" not in body:
            break
        if not try_click(pg, ["[aria-label='Close']", "button[aria-label*='close' i]"], "wizard-close"):
            pg.keyboard.press("Escape")
        pg.wait_for_timeout(2000)
    dump_dom(pg, "album")
    print("BODY album", pg.inner_text("body")[:1500].replace(chr(10), " | "), flush=True)
    if MODE != "explore":
        fx = os.path.join(tempfile.gettempdir(), "IMG_2024-06-08-12-10-00.jpg")
        open(fx, "wb").write(base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q=="))
        ts = datetime.datetime(2024, 6, 8, 12, 10, tzinfo=datetime.timezone.utc).timestamp()
        os.utime(fx, (ts, ts))
        dump_dom(pg, "before-save")
        # New button -> Upload files menu -> hidden file input
        if not try_click(pg, ["button:has-text('New')", "text=New"], "new-btn"):
            pg.mouse.click(565, 75); pg.wait_for_timeout(1500)
        pg.wait_for_timeout(1500); dump_dom(pg, "new-menu")
        print("BODY new-menu", pg.inner_text("body")[:1500].replace(chr(10), " | "), flush=True)
        try_click(pg, ["text=Upload files", "text=Upload file", "text=Upload"], "upload-item")
        pg.wait_for_timeout(1500); dump_dom(pg, "upload-open")
        pg.set_input_files("input[type=file]", fx)
        for i in range(10):
            pg.wait_for_timeout(3000)
            cur = get(); print("upload poll", i, cur, flush=True)
            if cur.get("getlastmodified"):
                break
        dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
