#!/usr/bin/env python3
"""docspell-31 website: web upload seeded PDF, expect filename kind.
51733725473 seed 422 fixed in prove_docspell31 (attachmentsOnly)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_docspell31 import seed, get, BASE, PDF_NAME
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
before = seed(); print("website before", str(before)[:800], flush=True)
pdf = os.path.join(EVID, PDF_NAME)
with open(pdf, "wb") as f:
    f.write(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
            b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]>>"
            b"endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    # Docspell login: account collective/login + password
    fill_any(pg, ["input[name=account]", "input#account",
                  "input[autocomplete=username]", "input[type=text]"],
             "parity/parity", "web-user")
    fill_any(pg, ["input[name=password]", "input[type=password]"],
             PASS, "web-pass")
    dump_dom(pg, "web-login-filled")
    click_any(pg, ["button:has-text('Login')", "button:has-text('Log in')",
                   "button[type=submit]", "input[type=submit]"], "web-submit")
    pg.wait_for_timeout(4000); dump_dom(pg, "web-after-login")
    if MODE != "explore":
        # dashboard has Drop files / Select… / Submit widget;
        # Select… opens a native chooser (51738319054: no file input
        # in DOM, nav click did not navigate)
        try:
            with pg.expect_file_chooser(timeout=10000) as fc:
                pg.click("text=Select…", timeout=5000)
            fc.value.set_files(pdf)
            print("file chooser set", flush=True)
        except Exception as e:
            print("chooser miss", str(e)[:300], flush=True)
            files = pg.locator("input[type=file]")
            print("file inputs", files.count(), flush=True)
            files.first.set_input_files(pdf)
        pg.wait_for_timeout(2500); dump_dom(pg, "before-save")
        # Submit is a non-button element (51742745886)
        pg.get_by_text("Submit", exact=True).first.click(timeout=8000)
        print("clicked step2-submit text", flush=True)
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get()
for i in range(42):
    if after.get("item_name_kind"):
        break
    time.sleep(10); after = get(); print("poll", i, after, flush=True)
write_result(before, after)
