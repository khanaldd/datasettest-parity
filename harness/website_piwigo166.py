#!/usr/bin/env python3
"""Piwigo web upload oracle piwigo-166."""
import os, sys, re, base64, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from prove_piwigo166 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", before, flush=True)
src = open(os.path.join(os.path.dirname(__file__), "prove_piwigo166.py")).read()
b64 = max(re.findall(r'b64decode\("([A-Za-z0-9+/=]{200,})"\)', src), key=len)
fx = os.path.join(tempfile.gettempdir(), "parity-piwigo.jpg")
open(fx,"wb").write(base64.b64decode(b64))
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width":1400,"height":900})
    pg.goto(WEB+"identification.php", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2000); dump_dom(pg,"identification")
    pg.fill("input[name=username]:visible", USER)
    pg.fill("input[name=password]:visible", PASS)
    pg.click("input[name=login], button:has-text('Login'), input[type=submit]")
    pg.wait_for_timeout(3000); dump_dom(pg,"after-login")
    pg.goto(WEB+"admin.php?page=photos_add", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg,"upload")
    # select album if a select exists
    select_by_option(pg, "Parity Album", "album-select")
    for pat,val,nm in (("name|title","Parity Piwigo 12916","name"),
                       ("author","Parity Author","author"),
                       ("description","Parity description","desc")):
        try: fill_by_label(pg,pat,val,nm)
        except Exception as e: print(nm,"miss",e,flush=True)
    dump_dom(pg,"before-save")
    try:
        pg.set_input_files("input[type=file]", fx); print("file set", flush=True)
    except Exception as e: print("file set fail", e, flush=True)
    pg.wait_for_timeout(3000); dump_dom(pg,"file-added")
    try_click(pg,["text=Start Upload","button:has-text('Upload')","input[type=submit]"],"start-upload")
    pg.wait_for_timeout(8000); dump_dom(pg,"after-save")
    print("after upload state", get(), flush=True)
    
    print("WEB166 metadata state", get(), flush=True)

    b.close()
after = get(); write_result(before, after)
