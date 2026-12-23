#!/usr/bin/env python3
"""moememos-399 website arm (LOCAL PREP ONLY). Memos web UI: post same
memo text with parity-image.png attached. MODE=explore: login+dump only.
Seed resets the server volume, so website arm starts from empty too."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_moememos399 import seed, get, make_png, BASE, IMG, USER, PASS
from playwright.sync_api import sync_playwright

EVID = os.environ.get("EVIDENCE_DIR", "evidence"); os.makedirs(EVID, exist_ok=True)
MODE = os.environ.get("MODE", "full")
before = seed(); print("website before", before)
img_path = make_png(os.path.join(EVID, IMG))
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/auth", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500); pg.screenshot(path=f"{EVID}/web-0.png"); print(pg.content()[:8000])
    for sel, val in [("input[name=username], input#username, input[type=text]", USER),
                     ("input[name=password], input#password, input[type=password]", PASS)]:
        try: pg.fill(sel, val, timeout=5000)
        except Exception as e: print("login fill fail", sel, e)
    for sel in ["button:has-text('Sign in')", "button:has-text('Login')", "button[type=submit]"]:
        try: pg.click(sel, timeout=4000); break
        except Exception as e: print("login click fail", sel, e)
    pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-home.png"); print(pg.content()[:8000])
    if MODE != "explore":
        # composer textarea on home
        for sel in ["textarea", "[contenteditable=true]"]:
            try:
                pg.click(sel, timeout=5000); pg.keyboard.type("Parity journal entry #parity"); break
            except Exception as e: print("composer fail", sel, e)
        pg.wait_for_timeout(1000); pg.screenshot(path=f"{EVID}/web-compose.png")
        print(pg.content()[:12000])
        # attach via hidden file input if present, else upload button + chooser
        try:
            pg.set_input_files("input[type=file]", img_path, timeout=5000)
        except Exception as e:
            print("direct file input fail, trying chooser", e)
            with pg.expect_file_chooser(timeout=10000) as fc:
                pg.click("button[aria-label*='image' i], button[aria-label*='upload' i], "
                         "button[aria-label*='attach' i]", timeout=5000)
            fc.value.set_files(img_path)
        pg.wait_for_timeout(3000); pg.screenshot(path=f"{EVID}/web-attached.png")
        for sel in ["button:has-text('Post')", "button:has-text('Save')", "button[type=submit]"]:
            try: pg.click(sel, timeout=4000); break
            except Exception as e: print("post click fail", sel, e)
        pg.wait_for_timeout(4000); pg.screenshot(path=f"{EVID}/web-after.png")
    b.close()
after = get(); print("website after", after)
json.dump({"tag": "website", "before": before, "after": after},
          open(f"{EVID}/website-result.json", "w"), indent=2)
