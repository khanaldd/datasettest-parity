#!/usr/bin/env python3
"""piwigo-139 website arm: Piwigo web admin upload same photo/album/name/
description/3 tags. Explore dumps DOM each step; verdict from ws.php readback
via prove_piwigo139.get(). Made-up account only."""
import os, sys, base64, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from prove_piwigo139 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", str(before)[:900], flush=True)
jpg = base64.b64decode("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////2wBDAf//////////////////////////////////////////////////////////////////////////////////////wAARCAABAAEDASIAAhEBAxEB/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/xAAUAQEAAAAAAAAAAAAAAAAAAAAA/8QAFBEBAAAAAAAAAAAAAAAAAAAAAP/aAAwDAQACEQMRAD8AvwH/2Q==")
fx = os.path.join(tempfile.gettempdir(), "parity-piwigo-web.jpg")
open(fx, "wb").write(jpg)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(WEB + "identification.php", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(2000); dump_dom(pg, "identification")
    pg.fill("input[name=username]:visible", USER)
    pg.fill("input[name=password]:visible", PASS)
    dump_dom(pg, "before-login")
    pg.click("input[name=login], button:has-text('Login'), input[type=submit]")
    pg.wait_for_timeout(3000); dump_dom(pg, "after-login")
    pg.goto(WEB + "admin.php?page=photos_add", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "photos-add")
    # Album selector (selectize/tokenize or plain select): pick Parity Album
    print("album select", select_by_option(pg, "Parity Album", "album"), flush=True)
    pg.wait_for_timeout(1000); dump_dom(pg, "album-picked")
    # Tags: token input usually #tags / input[name=tags]; type each + Enter/comma
    for t in ("parity-tag-1", "parity-tag-2", "parity-tag-3"):
        done = False
        for sel in ("#tags", "input[name=tags]", ".token-input input",
                    "input[placeholder*='tag' i]"):
            try:
                pg.click(sel, timeout=3000); pg.keyboard.type(t, delay=60)
                pg.wait_for_timeout(1200); dump_dom(pg, "tag-typed-" + t)
                # click autocomplete suggestion if present, else Enter
                sug = pg.query_selector(f"text={t}")
                if sug:
                    try: sug.click(timeout=3000)
                    except Exception: pg.keyboard.press("Enter")
                else:
                    pg.keyboard.press("Enter")
                pg.wait_for_timeout(800); done = True; break
            except Exception as e:
                print("tag fill miss", sel, str(e)[:140], flush=True)
        print("tag", t, "done", done, flush=True)
    dump_dom(pg, "tags-filled")
    # Name/description if present on this form
    for pat, val, nm in (("name|title", "Parity Piwigo 12915", "name"),
                         ("description", "Parity description", "desc")):
        try: fill_by_label(pg, pat, val, nm)
        except Exception as e: print(nm, "miss", e, flush=True)
    dump_dom(pg, "before-save")
    # File input (plupload hidden input)
    inputs = pg.query_selector_all("input[type=file]")
    print("file inputs", len(inputs), flush=True)
    if inputs:
        inputs[0].set_input_files(fx)
    pg.wait_for_timeout(4000); dump_dom(pg, "file-set")
    try_click(pg, ["text=Start Upload", "text=Start upload", "#startUpload",
                   "button:has-text('Upload')", "input[value*='Upload']"], "start-upload")
    pg.wait_for_timeout(8000); dump_dom(pg, "after-save")
    # Some flows then show properties form for uploaded photo(s): fill+save
    body = pg.inner_text("body")
    if "parity-tag-1" not in body or "Properties" in body:
        dump_dom(pg, "properties-check")
    b.close()
after = get(); write_result(before, after)
