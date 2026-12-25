#!/usr/bin/env python3
"""linkwarden-1621 website arm: A previously saved (API seed), add B by
URL on web, organise name/collection/tag/description, save.
Right: A_count=1, B organised. DOM dumped every step."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from linkwarden_common import (BASE, URL_B, NAME, COLLECTION, TAG, DESC,
                               PASS_LW, seed, get)
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

s = seed("website", seed_a=True)
before = get()
print("website before", before, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    # login form (username or email + password)
    fill_any(pg, ["input[name=username]", "input#username",
                  "input[placeholder*='sername' i]", "input[type=text]"],
             s["user"], "web-user")
    fill_any(pg, ["input[name=password]", "input#password",
                  "input[type=password]"], PASS_LW, "web-pass")
    dump_dom(pg, "login-filled")
    click_any(pg, ["button:has-text('Log in')", "button:has-text('Login')",
                   "button:has-text('Sign in')", "button[type=submit]"],
              "web-login-submit")
    pg.wait_for_timeout(5000); dump_dom(pg, "home")
    # New Link
    click_any(pg, ["button:has-text('New Link')", "a:has-text('New Link')",
                   "text=New Link"], "new-link")
    pg.wait_for_timeout(2000); dump_dom(pg, "new-link-modal")
    fill_any(pg, ["input[placeholder*='example.com' i]",
                  "input[name=url]", "input#url", "input[type=url]"],
             URL_B, "web-url")
    dump_dom(pg, "url-filled")
    # Collection react-select (run 51716721693: react-select-2-input,
    # current value Unorganized). Click, type, pick option.
    try_click(pg, ["input[id^='react-select']", "text=Unorganized"],
              "collection-open")
    pg.wait_for_timeout(1000); dump_dom(pg, "collection-open")
    try:
        pg.keyboard.type(COLLECTION, delay=40)
    except Exception as e:
        print("collection type miss", e, flush=True)
    pg.wait_for_timeout(1200); dump_dom(pg, "collection-typed")
    if not try_click(pg, [f"[role=option]:has-text('{COLLECTION}')",
                          f"div:has-text('{COLLECTION}') >> nth=-1",
                          f"text={COLLECTION}"], "collection-pick"):
        pg.keyboard.press("Enter")
    pg.wait_for_timeout(1000); dump_dom(pg, "collection-done")
    # More options reveals name/tags/description
    try_click(pg, ["button:has-text('More Options')",
                   "text=More Options", "button:has-text('More options')"],
              "more-options")
    pg.wait_for_timeout(1500); dump_dom(pg, "more-options-open")
    fill_any(pg, ["input[placeholder*='auto generated' i]"], NAME, "web-name")
    # Tags react-select (second react-select input): type + pick existing
    pg.evaluate("""() => { const els=[...document.querySelectorAll(
      "input[id^='react-select']")]; if (els[1]) { els[1].focus();
      els[1].click(); } }""")
    pg.wait_for_timeout(800); dump_dom(pg, "tag-open")
    pg.keyboard.type(TAG, delay=40)
    pg.wait_for_timeout(1200); dump_dom(pg, "tag-typed")
    if not try_click(pg, [f"[role=option]:has-text('{TAG}')",
                          f"div:has-text('{TAG}') >> nth=-1"], "tag-pick"):
        pg.keyboard.press("Enter")
    pg.wait_for_timeout(1000); dump_dom(pg, "tag-done")
    fill_any(pg, ["textarea[placeholder*='Notes' i]", "textarea"], DESC,
             "web-desc")
    dump_dom(pg, "before-save")
    click_any(pg, ["button:has-text('Create Link')",
                   "button:has-text('Save')", "button[type=submit]"], "web-save")
    pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
    b.close()

after = get()
print("website after", after, flush=True)
write_result(before, after)
