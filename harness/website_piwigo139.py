#!/usr/bin/env python3
"""Piwigo web upload oracle piwigo-139."""
import os, sys, re, base64, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from prove_piwigo139 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", before, flush=True)
src = open(os.path.join(os.path.dirname(__file__), "prove_piwigo139.py")).read()
b64 = max(re.findall(r'b64decode\("([A-Za-z0-9+/=]{200,})"\)', src), key=len)
fx = os.path.join(tempfile.gettempdir(), "parity-piwigo.jpg")
open(fx,"wb").write(base64.b64decode(b64))
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width":1400,"height":900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2000); dump_dom(pg,"landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss", e, flush=True)
    pg.goto(WEB+"admin.php?page=photos_add", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg,"upload")
    # select album if a select exists
    select_by_option(pg, "Parity Album", "album-select")
    dump_dom(pg,"before-save")
    try:
        pg.set_input_files("input[type=file]", fx); print("file set", flush=True)
    except Exception as e: print("file set fail", e, flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg,"file-added")
    try_click(pg,["text=Start Upload","button:has-text('Upload')","input[type=submit]"],"start-upload")
    pg.wait_for_timeout(8000); dump_dom(pg,"after-save")
    print("after upload state", get(), flush=True)
    
    # Tag the uploaded photo via batch/single edit if tags not set:
    # open photo edit from admin photos list search
    if get().get("tags") != "all 3":
        pg.goto(WEB+"admin.php?page=photos_add", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(2000); dump_dom(pg,"reupload-page")
        print("WEB139 tags still", get(), flush=True)

    b.close()
after = get(); write_result(before, after)
