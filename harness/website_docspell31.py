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
        try_click(pg, ["text=Upload", "a:has-text('Upload')",
                       "[aria-label*='Upload' i]"], "step0-upload-nav")
        pg.wait_for_timeout(2500); dump_dom(pg, "step0-upload")
        files = pg.locator("input[type=file]")
        print("file inputs", files.count(), flush=True)
        if files.count() == 0:
            try_click(pg, ["text=Select files", "text=Browse",
                           "button:has-text('Upload')"], "step1-browse")
            pg.wait_for_timeout(1500); dump_dom(pg, "step1-browse")
            files = pg.locator("input[type=file]")
            print("file inputs after browse", files.count(), flush=True)
        files.first.set_input_files(pdf)
        pg.wait_for_timeout(2500); dump_dom(pg, "before-save")
        try_click(pg, ["button:has-text('Upload')",
                       "button:has-text('Submit')",
                       "button:has-text('Save')",
                       "button[type=submit]"], "step2-submit")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get()
for i in range(18):
    if after.get("item_name_kind"):
        break
    time.sleep(10); after = get(); print("poll", i, after, flush=True)
write_result(before, after)
