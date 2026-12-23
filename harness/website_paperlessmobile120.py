#!/usr/bin/env python3
"""paperless-mobile-120 web upload website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_paperlessmobile120 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        try_click(pg, ["text=Upload", "[aria-label*='Upload' i]"], "upload"); dump_dom(pg, "upload")
        print("WEB GATE: upload Kassenbon_2023-02-23_05.29.pdf (FIXTURE_PATH env), same correspondent/type/tag; title must derive full stem", flush=True)
        import os as _os
        fx = _os.environ.get("FIXTURE_PATH", "")
        if not fx:
            import tempfile
            fx=_os.path.join(tempfile.gettempdir(),"Kassenbon_2023-02-23_05.29.pdf")
            open(fx,"wb").write(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")
        dump_dom(pg, "before-save")
        if fx:
            print("file inputs", pg.locator("input[type=file]").count(), flush=True)
            for _idx in range(pg.locator("input[type=file]").count()):
                try:
                    pg.locator("input[type=file]").nth(_idx).set_input_files(fx)
                    print("set file input",_idx,flush=True)
                except Exception as e: print("file input miss",_idx,str(e)[:200],flush=True)
            for _i in range(12):
                pg.wait_for_timeout(5000); print("upload poll",_i,get(),flush=True)
                if get().get("title"): break
        else: print("FIXTURE_PATH not set: explore only", flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
