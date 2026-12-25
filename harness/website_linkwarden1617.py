#!/usr/bin/env python3
"""linkwarden-1617 website arm: same task on the web UI — save URL,
name 'Parity Linkwarden 1617', collection 'Reading Parity', new tag
'Nature', description 'Tag creation check'. Expect tags=[Nature].
Selectors locked from explore runs 51715766840 / 51716664175:
Create New Link modal, More Options expands Name/Tags/Description;
collection+tags are react-select inputs (1st/2nd)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from prove_linkwarden1617 import seed, get, BASE, LW_USER, URL, NAME, COLL, TAG, DESC
from common import PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed()
print("website before", json.dumps(before), flush=True)
err = None
try:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(2500); dump_dom(pg, "login")
        pg.fill("input[name=username]", LW_USER, timeout=10000)
        pg.fill("input[type=password]", PASS, timeout=10000)
        click_any(pg, ["button:has-text('Login')", "button[type=submit]"], "login")
        pg.wait_for_timeout(5000); dump_dom(pg, "home")
        click_any(pg, ["button:has-text('New Link')"], "new-link")
        pg.wait_for_timeout(2500); dump_dom(pg, "new-link-form")
        pg.fill("input[placeholder*='example.com' i]", URL, timeout=10000)
        try_click(pg, ["button:has-text('More Options')"], "more-options")
        pg.wait_for_timeout(2000); dump_dom(pg, "more-options")
        pg.fill("input[placeholder*='auto generated' i]", NAME, timeout=10000)
        # collection: 1st react-select, type + Enter (option auto-focused)
        rs = pg.locator("input[id^='react-select']")
        print("react-select count", rs.count(), flush=True)
        rs.nth(0).click(timeout=10000)
        pg.keyboard.type(COLL); pg.wait_for_timeout(1500)
        dump_dom(pg, "coll-typed")
        pg.keyboard.press("Enter"); pg.wait_for_timeout(1200)
        dump_dom(pg, "coll-done")
        # tags: 2nd react-select (creatable), type Nature + create option
        rs = pg.locator("input[id^='react-select']")
        print("react-select count2", rs.count(), flush=True)
        rs.nth(1).click(timeout=10000)
        pg.keyboard.type(TAG); pg.wait_for_timeout(2000)
        dump_dom(pg, "tag-typed")
        if try_click(pg, [f"text=Create \\\"{TAG}\\\"", f"text=Create '{TAG}'",
                          f"[role=option]:has-text('{TAG}')",
                          f"div:has-text('Create') >> text={TAG}"],
                     "tag-create", timeout=4000) is None:
            pg.keyboard.press("Enter")
            print("pressed Enter for tag", flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "tag-done")
        pg.fill("textarea[placeholder*='Notes' i]", DESC, timeout=10000)
        dump_dom(pg, "before-save")
        click_any(pg, ["button:has-text('Create Link')"], "save")
        pg.wait_for_timeout(6000); dump_dom(pg, "after-save")
        b.close()
except Exception as e:
    err = repr(e)
    print("WEBSITE ERROR", err, flush=True)
after = get()
print("website after", json.dumps(after), flush=True)
res = {"tag": "website", "before": before, "after": after}
if err:
    res["error"] = err
json.dump(res, open(os.path.join(EVID, "website-result.json"), "w"), indent=2)
print(json.dumps(res, indent=2))
