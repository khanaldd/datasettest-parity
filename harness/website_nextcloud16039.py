#!/usr/bin/env python3
"""nextcloud-16039 website arm (LOCAL PREP ONLY): Nextcloud web Sharing panel,
same edit (label v2, expiry 2027-01-15, hide download, view-only), download
limit untouched. Expect remaining=3. MODE=explore: login+DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextcloud16039 import seed, get, BASE
from common import USER, PASS
from web_common import *
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000)
    login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/files/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000)
    for _ in range(3):  # first-run modal (51479493627): Escape no-op, click X
        pg.mouse.click(917, 175); pg.wait_for_timeout(800)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
    dump_dom(pg, "files")
    if MODE != "explore":
        pg.goto(BASE + "/apps/files/files?dir=%2FProjects%2F2026%2FClients",
                wait_until="networkidle", timeout=90000)
        pg.wait_for_timeout(3000); dump_dom(pg, "in-Clients")
        # Share action: "Shared" link on file row (51486954589)
        try:
            pg.get_by_text("Shared", exact=True).first.click(timeout=8000)
        except Exception:
            pg.mouse.click(920, 200)
        pg.wait_for_timeout(2500); dump_dom(pg, "sharing-panel")
        # Edit existing link share (pencil / settings / label row).
        pg.mouse.click(1238, 545); pg.wait_for_timeout(1500)
        dump_dom(pg, "share-menu")
        try_click(pg, ["text=Customize link", "text=Settings",
                       "[aria-label*='edit' i]", "button:has-text('Edit')",
                       "text=Harbour client copy"], "edit-link")
        pg.wait_for_timeout(2000); dump_dom(pg, "share-editor")
        try:
            fill_by_label(pg, "label", "Harbour client copy v2", "label")
        except Exception as e:
            print("label fill miss", e, flush=True)
        # Expiry: enable + date input (native date or text).
        check_by_label(pg, "expir", True, "expiry-on")
        try:
            fill_by_label(pg, "expir|date", "2027-01-15", "expiry-date")
        except Exception as e:
            print("expiry fill miss", e, flush=True)
        check_by_label(pg, "hide download", True, "hide-download")
        # View-only permission radio/select.
        if not check_by_label(pg, "view.only|can view", True, "view-only"):
            select_by_option(pg, "view.only|can view", "view-only-select")
        dump_dom(pg, "filled")
        # Download-limit field deliberately untouched.
        click_any(pg, ["button:has-text('Save')", "button:has-text('Update')",
                       "button[type=submit]"], "save")
        pg.wait_for_timeout(3500); dump_dom(pg, "after")
    b.close()
after = get()
write_result(before, after)
