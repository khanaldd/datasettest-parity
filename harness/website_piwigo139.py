#!/usr/bin/env python3
"""piwigo-139 website arm: Piwigo web admin upload same photo/album/name/
description/3 tags. Explore dumps DOM each step; verdict from ws.php readback
via prove_piwigo139.get(). Made-up account only."""
import os, sys, base64, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from prove_piwigo139 import seed, get, PORT, client, _all_images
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
    pg.fill("#username", USER)
    pg.fill("#password", PASS)
    dump_dom(pg, "before-login")
    pg.locator("form:has(#username) input[type=submit]").click()
    pg.wait_for_timeout(3000); dump_dom(pg, "after-login")
    pg.goto(WEB + "admin.php?page=photos_add", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "photos-add")
    # Upload form has only album+files (51736872528); tags/name are set
    # afterwards via "Manage this set of 1 photos" (batch manager).
    inputs = pg.query_selector_all("input[type=file]")
    print("file inputs", len(inputs), flush=True)
    if inputs:
        inputs[0].set_input_files(fx)
    pg.wait_for_timeout(4000); dump_dom(pg, "file-set")
    try_click(pg, ["text=Start Upload", "text=Start upload", "#startUpload",
                   "button:has-text('Upload')", "input[value*='Upload']"], "start-upload")
    pg.wait_for_timeout(8000); dump_dom(pg, "after-save")
    try_click(pg, ["text=Manage this set of 1 photos", "a:has-text('Manage this set')"], "manage-set")
    pg.wait_for_timeout(4000); dump_dom(pg, "manage")
    print("manage inputs", pg.evaluate("() => [...document.querySelectorAll('input,textarea,select')].map(e=>e.name+'|'+e.id+'|'+e.type).join(',')"), flush=True)
    print("manage links", pg.evaluate("() => [...document.querySelectorAll('a')].map(e=>(e.textContent||'').trim()+'|'+(e.title||'')+'|'+e.getAttribute('href')).join(' ;; ').slice(0,3000)"), flush=True)
    # Edit-photo properties form: name/tags/description
    try_click(pg, ["a:has-text('single mode')", "a[title='Edit photo']"], "edit-photo")
    pg.wait_for_timeout(3000); dump_dom(pg, "unit")
    print("unit inputs", pg.evaluate("() => [...document.querySelectorAll('input,textarea,select')].map(e=>e.name+'|'+e.id+'|'+e.type+'|'+(e.value||'').slice(0,40)).join(',')"), flush=True)
    print("unit body", pg.inner_text("body")[:2000], flush=True)
    for sel, val, nm in (("input[name^=name-]", "Parity Piwigo 12915", "name"),
                         ("input[name=title]", "Parity Piwigo 12915", "name-title"),
                         ("textarea[name^=description-]", "Parity description", "desc"),
                         ("textarea[name=comment]", "Parity description", "desc-comment")):
        try:
            pg.fill(sel, val, timeout=4000); print("filled", nm, sel, flush=True)
        except Exception as e:
            print(nm, "fill miss", sel, str(e)[:140], flush=True)
    for tname in ("parity-tag-1", "parity-tag-2", "parity-tag-3"):
        done=False
        for sel in (".token-input-list input", "li.token-input-input-token input",
                    "select[name^='tags-'] + div input", "#tags",
                    "input[name=tags]", ".token-input input"):
            try:
                pg.click(sel, timeout=3000); pg.keyboard.type(tname, delay=60)
                pg.wait_for_timeout(1500); dump_dom(pg, "tag-typed-"+tname)
                sug = pg.query_selector(f"li:has-text('{tname}')")
                if sug:
                    try: sug.click(timeout=3000)
                    except Exception: pg.keyboard.press("Enter")
                else:
                    pg.keyboard.press("Enter")
                pg.wait_for_timeout(800); done=True; break
            except Exception as e:
                print("tag fill miss", sel, str(e)[:120], flush=True)
        print("tag", tname, "done", done, flush=True)
    dump_dom(pg, "before-save")
    try_click(pg, ["input[name=submit]", "input[type=submit][value*='Save']",
                   "button:has-text('Save')", "input[value='Submit']",
                   "#applyAction", "input[type=submit]"], "save-properties")
    pg.wait_for_timeout(5000); dump_dom(pg, "after-properties-save")
    b.close()
after = get(); write_result(before, after)
