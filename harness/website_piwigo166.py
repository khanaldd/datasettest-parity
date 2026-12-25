#!/usr/bin/env python3
"""piwigo-166 website arm: web upload same EXIF fixture to Parity Album."""
import os,sys,base64,tempfile
sys.path.insert(0,os.path.dirname(__file__))
from prove_piwigo166 import seed,get,PORT,FIXTURE_B64,FIXTURE_NAME
from common import USER,PASS
from web_common import *  # noqa
from playwright.sync_api import sync_playwright
WEB=f"http://127.0.0.1:{PORT}/"
before=seed(); print("website before",before,flush=True)
fx=os.path.join(tempfile.gettempdir(),FIXTURE_NAME)
open(fx,"wb").write(base64.b64decode(FIXTURE_B64))
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    pg=b.new_page(viewport={"width":1280,"height":1000})
    pg.goto(WEB+"identification.php",wait_until="networkidle",timeout=90000)
    pg.wait_for_timeout(2000); dump_dom(pg,"landing")
    login_generic(pg,USER,PASS,"web-login")
    pg.goto(WEB+"admin.php?page=photos_add",wait_until="networkidle",timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg,"upload")
    print("album select",select_by_option(pg,"Parity Album","album"),flush=True)
    dump_dom(pg,"before-save")
    # plupload hidden file input
    try:
        pg.set_input_files("input[type=file]",fx,timeout=10000)
        print("file set via input[type=file]",flush=True)
    except Exception as e:
        print("file set fail",e,flush=True)
        # try clicking add files then file chooser
        with pg.expect_file_chooser(timeout=10000) as fc:
            try_click(pg,["text=Add files","text=Select files","#addFiles","a:has-text('Add')"],"add-files")
        fc.value.set_files(fx); print("file set via chooser",flush=True)
    pg.wait_for_timeout(4000); dump_dom(pg,"file-added")
    try_click(pg,["text=Start upload","#startUpload","a:has-text('Start')","button:has-text('Upload')","input[value*='Upload']"],"start-upload")
    for i in range(6):
        pg.wait_for_timeout(5000); dump_dom(pg,f"uploading{i}")
        if get().get("metadata")!="missing/default": break
    dump_dom(pg,"after-save")
    b.close()
after=get(); write_result(before,after)
