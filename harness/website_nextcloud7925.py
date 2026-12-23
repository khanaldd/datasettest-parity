#!/usr/bin/env python3
"""nextcloud-7925 website: share path /A/B (LOCAL PREP ONLY, not run, NOT PROVEN)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloud7925 import seed, get, BASE, A, B, EMAIL
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/files/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(5000); dump_dom(pg, "files")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(1500); dump_dom(pg, "files-after-esc")
    if MODE != "explore":
        for name in (A, B):
            click_any(pg, ["a.new", ".button.new", "button:has-text('New')",
                           "[aria-label*='new' i]"], "new")
            pg.wait_for_timeout(2000); dump_dom(pg, "new-menu")
            click_any(pg, ["text=New folder"], "new-folder")
            pg.wait_for_timeout(2000); dump_dom(pg, "folder-form")
            fill_by_label(pg, "folder|name", name, "folder-name")
            dump_dom(pg, f"before-save-{name}")
            if not try_click(pg, [".icon-confirm", "button.icon-confirm",
                                  "form button"], "create-arrow"):
                pg.keyboard.press("Enter")
            dump_dom(pg, "create-enter")
            pg.wait_for_timeout(3000); dump_dom(pg, f"after-save-{name}")
            if name == A:
                click_any(pg, [f"text={A}"], "open-a")
                pg.wait_for_timeout(3000); dump_dom(pg, "a-open")
        try_click(pg, [f"[aria-label*='share' i]"], "share-icon")
        pg.wait_for_timeout(3000); dump_dom(pg, "share-open")
        try_click(pg, ["text=Sharing"], "sharing-tab")
        pg.wait_for_timeout(2000); dump_dom(pg, "sharing-tab")
        fill_by_label(pg, "share|email|name", EMAIL, "email")
        pg.wait_for_timeout(3000); dump_dom(pg, "email-typed")
        dump_dom(pg, "before-save")
        click_any(pg, [f"text={EMAIL}", "text=parity-ext",
                       "button:has-text('Share')"], "share-confirm")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
