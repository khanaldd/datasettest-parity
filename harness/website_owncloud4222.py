#!/usr/bin/env python3
"""owncloud-4222 website arm (LOCAL PREP ONLY): ownCloud web Files, copy
parity-notes same folder (keep both), rename, move to Archive 4222.
Explore: seed+login+DOM only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_owncloud4222 import seed, get, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    dump_dom(pg, "home")
    # First-run "safe home" dialog blocks file clicks (51323348249)
    for _ in range(3):
        try: pg.keyboard.press("Escape")
        except Exception: pass
        pg.wait_for_timeout(800)
        closed=pg.evaluate("""()=>{const els=[...document.querySelectorAll('a,button,span,div')];
          const x=els.find(e=>['×','x','Close'].includes((e.textContent||'').trim())&&e.offsetParent);
          if(x){x.click();return x.textContent.trim();} return null;}""")
        print("dialog close",closed,flush=True)
        if not pg.locator("text=A safe home for all your data").count(): break
    dump_dom(pg, "home-dismissed")
    if MODE != "explore":
        pg.goto(BASE + "/apps/files/?dir=/Parity%20Files%204222",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000)
        pg.wait_for_timeout(2500); dump_dom(pg, "in-folder")
        row = pg.locator("tr:has-text('parity-notes'), [data-file='parity-notes']").first
        # ownCloud web: ... actions menu in row (51331366390 screenshot)
        box=row.bounding_box(); print("row box",box,flush=True)
        if box:
            # select checkbox first: toolbar may expose Copy/Move
            pg.mouse.move(box["x"]+30, box["y"]+box["height"]/2); pg.wait_for_timeout(800)
            pg.mouse.click(box["x"]+30, box["y"]+box["height"]/2); pg.wait_for_timeout(1500)
            dump_dom(pg, "selected")
            print("selected dom", pg.evaluate("() => [...document.querySelectorAll('a,button,li')].map(e=>(e.textContent||'').trim()).filter(x=>x).slice(0,80)"), flush=True)
            pg.mouse.move(box["x"]+box["width"]*0.82, box["y"]+box["height"]/2); pg.wait_for_timeout(800)
            pg.mouse.click(box["x"]+box["width"]*0.82, box["y"]+box["height"]/2); pg.wait_for_timeout(1500)
        print("menu dom", pg.evaluate("() => [...document.querySelectorAll('a,li')].map(e=>(e.textContent||'').trim()).filter(x=>x).slice(0,60)"), flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "file-menu")
        print("actions click", pg.evaluate("""()=>{const els=[...document.querySelectorAll('a,button,li,span')];
          const a=els.filter(e=>(e.textContent||'').trim()=='Actions'&&e.offsetParent).pop();
          if(a){a.click();return true;} return false;}"""), flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "actions-menu")
        print("actions dom", pg.evaluate("() => [...document.querySelectorAll('a,li')].map(e=>(e.textContent||'').trim()).filter(x=>x).slice(-40)"), flush=True)
        # ownCloud 10 web has no Copy/Move action (51354747643 menu:
        # Details/Rename/Download/Delete only). Web route to same goal:
        # Download original, upload it into Archive 4222 as
        # parity-notes-copy (original unchanged).
        import tempfile, os as _os, shutil
        with pg.expect_download(timeout=30000) as _dl:
            print("download click", pg.evaluate("""()=>{const els=[...document.querySelectorAll('a,button,li,span')];
              const a=els.filter(e=>(e.textContent||'').trim()=='Download'&&e.offsetParent).pop();
              if(a){a.click();return true;} return false;}"""), flush=True)
        _path=_dl.value.path(); print("downloaded",_path,flush=True)
        _dest=_os.path.join(tempfile.gettempdir(),"parity-notes-copy")
        shutil.copyfile(_path,_dest)
        pg.goto(BASE + "/apps/files/?dir=/Parity%20Files%204222/Archive%204222",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "archive-folder")
        dump_dom(pg, "before-save")
        print("file inputs", pg.locator("input[type=file]").count(), flush=True)
        try:
            pg.set_input_files("input[type=file]", _dest)
        except Exception as e:
            print("direct upload miss",str(e)[:200],flush=True)
            click_any(pg, ["text=New", "a:has-text('New')", "#new"], "new-menu")
            pg.wait_for_timeout(1500); dump_dom(pg, "new-menu")
            pg.set_input_files("input[type=file]", _dest)
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
