#!/usr/bin/env python3
"""Piwigo web upload oracle piwigo-166."""
import os, sys, re, base64, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from prove_piwigo166 import seed, get, PORT, FIXTURE_B64, FIXTURE_B64
from common import USER, PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", before, flush=True)
b64 = FIXTURE_B64
fx = os.path.join(tempfile.gettempdir(), "parity-piwigo.jpg")
_j=base64.b64decode(b64); _c=b"parity-arm-website"; _j=_j[:2]+b"\xff\xfe"+(len(_c)+2).to_bytes(2,"big")+_c+_j[2:]
open(fx,"wb").write(_j)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width":1400,"height":900})
    pg.goto(WEB+"identification.php", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2000); dump_dom(pg,"identification")
    pg.fill("input[name=username]:visible", USER)
    pg.fill("input[name=password]:visible", PASS)
    pg.press("input[name=password]:visible", "Enter")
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
