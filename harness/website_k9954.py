#!/usr/bin/env python3
"""k9-954 website: Roundcube edit seeded draft, save, attachment stays.
51733783645 single click only selects; no Edit button. Fix: dblclick
draft row opens composer; subject fill; Save draft toolbar."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_k9954 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT+1}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    fill_any(pg, ["#rcmloginuser", "input[name=_user]"], USER, "web-user")
    fill_any(pg, ["#rcmloginpwd", "input[name=_pass]"], PASS, "web-pass")
    click_any(pg, ["#rcmloginsubmit", "input[type=submit]"], "web-submit")
    pg.wait_for_timeout(4000); dump_dom(pg, "web-after-login")
    if MODE != "explore":
        try_click(pg, ["text=Drafts"], "drafts")
        pg.wait_for_timeout(3500); dump_dom(pg, "drafts")
        pg.locator("text=Parity draft 954").first.dblclick(timeout=8000)
        pg.wait_for_timeout(4000); dump_dom(pg, "composer")
        fill_any(pg, ["#compose-subject", "input[name=_subject]"],
                 "Parity draft 954 edited", "subject")
        try:
            fill_any(pg, ["#composebody", "textarea[name=_message]"],
                     "Edited draft body 954.", "body")
        except Exception as e:
            print("body fill miss", e, flush=True)
        dump_dom(pg, "before-save")
        click_any(pg, ["a.button.save", "[title='Save draft']",
                       "[title*='Save' i]", "text=Save draft",
                       "button:has-text('Save')"], "save")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
