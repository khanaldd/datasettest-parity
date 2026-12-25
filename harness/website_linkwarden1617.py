#!/usr/bin/env python3
"""linkwarden-1617 website arm: same task on the web UI — save URL,
name 'Parity Linkwarden 1617', collection 'Reading Parity', new tag
'Nature', description 'Tag creation check'. Expect tags=[Nature].
Adaptive/explore-first: DOM dumped at every step."""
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
        # username + password (labels/placeholders vary)
        filled_user = False
        for sel in ["input[name=username]", "input[placeholder*='sername' i]",
                    "input[type=text]", "input:not([type=password])"]:
            try:
                pg.fill(sel, LW_USER, timeout=4000); filled_user = True
                print("filled user via", sel, flush=True); break
            except Exception as e:
                print("user fill miss", sel, str(e)[:120], flush=True)
        pg.fill("input[type=password]", PASS, timeout=10000)
        click_any(pg, ["button:has-text('Sign In')", "button:has-text('Sign in')",
                       "button:has-text('Login')", "button[type=submit]"], "login")
        pg.wait_for_timeout(5000); dump_dom(pg, "home")
        # New link
        click_any(pg, ["button:has-text('New Link')", "a:has-text('New Link')",
                       "button:has-text('Add Link')",
                       "[aria-label*='new link' i]"], "new-link")
        pg.wait_for_timeout(2500); dump_dom(pg, "new-link-form")
        # URL first
        for sel in ["input[placeholder*='example.com' i]",
                    "input[placeholder*='URL' i]", "input[name=url]",
                    "input[type=url]"]:
            try:
                pg.fill(sel, URL, timeout=4000)
                print("filled url via", sel, flush=True); break
            except Exception as e:
                print("url fill miss", sel, str(e)[:120], flush=True)
        dump_dom(pg, "url-filled")
        # expand name/tags/description
        try_click(pg, ["button:has-text('More Options')"], "more-options")
        pg.wait_for_timeout(2000); dump_dom(pg, "more-options")
        # Optional same-form fields if present (name/collection/tags/desc)
        for pat, val in [("name|title", NAME), ("description", DESC)]:
            try:
                fill_by_label(pg, pat, val, pat)
            except Exception as e:
                print("optional fill miss", pat, str(e)[:120], flush=True)
        # collection picker: click select-like control, choose Reading Parity
        coll_done = False
        for sel in ["input[id^='react-select']"]:
            try:
                pg.click(sel, timeout=3000)
                pg.keyboard.type(COLL); pg.wait_for_timeout(1500)
                dump_dom(pg, "coll-typed")
                if try_click(pg, [f"[role=option]:has-text('{COLL}')",
                                  f"text={COLL}"], "coll-option", timeout=3000):
                    coll_done = True
                break
            except Exception as e:
                print("coll react-select miss", str(e)[:160], flush=True)
        if not coll_done and try_click(pg, [f"text={COLL}"], "coll-direct", timeout=2000) is None:
            for sel in ["text=Collection", "[placeholder*='ollection' i]",
                        "button:has-text('Unorganized')"]:
                if try_click(pg, [sel], "coll-open", timeout=2000):
                    pg.wait_for_timeout(1500); dump_dom(pg, "coll-picker")
                    try_click(pg, [f"text={COLL}"], "coll-pick", timeout=3000)
                    break
        pg.wait_for_timeout(1000); dump_dom(pg, "before-tags")
        # tags: type Nature in tag input, press Enter / click create option
        tag_filled = False
        for sel in ["input[placeholder*='tag' i]", "input[name*=tag i]"]:
            try:
                pg.fill(sel, TAG, timeout=4000); tag_filled = True
                print("filled tag via", sel, flush=True); break
            except Exception as e:
                print("tag fill miss", sel, str(e)[:120], flush=True)
        if not tag_filled:
            try:
                fill_by_label(pg, "tag", TAG, "tag")
                tag_filled = True
            except Exception as e:
                print("tag label fill miss", str(e)[:160], flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "tag-typed")
        if try_click(pg, [f"text=Create \\\"{TAG}\\\"", f"text=Add \\\"{TAG}\\\"",
                          f"button:has-text('{TAG}')",
                          f"[role=option]:has-text('{TAG}')"],
                     "tag-create", timeout=3000) is None:
            pg.keyboard.press("Enter")
            print("pressed Enter for tag", flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "tag-done")
        click_any(pg, ["button:has-text('Save Link')", "button:has-text('Save')",
                       "button:has-text('Create')", "button[type=submit]"],
                  "save")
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
