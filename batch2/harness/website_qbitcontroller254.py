#!/usr/bin/env python3
"""qbitcontroller-254 website arm (LOCAL PREP ONLY): qBittorrent 4.6.7 WebUI
RSS Downloader, same rule as app. Expect layout NoSubfolder.
MODE=explore: login + RSS DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_qbitcontroller254 import seed, get, wait_get, BASE, QUSER, QPASS
from web_common import *
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500)
    login_generic(pg, QUSER, QPASS, "web-login")
    # RSS tab in stock WebUI toolbar/tabs.
    try_click(pg, ["#rssTab", "a:has-text('RSS')", "button:has-text('RSS')",
                   "text=RSS"], "rss-tab")
    pg.wait_for_timeout(2000); dump_dom(pg, "rss")
    try_click(pg, ["button:has-text('RSS Downloader')", "text=RSS Downloader",
                   "#rssDownloaderButton"], "rss-downloader")
    pg.wait_for_timeout(2000); dump_dom(pg, "downloader")
    if MODE != "explore":
        click_any(pg, ["button:has-text('New rule')", "button:has-text('Add rule')",
                       "text=New rule", "#newRuleButton"], "new-rule")
        pg.wait_for_timeout(1500); dump_dom(pg, "rule-dialog")
        # Rule-name prompt dialog first in stock WebUI, then editor dialog.
        try:
            fill_by_label(pg, "rule.*name|name", "parity-rule", "rule-name")
            click_any(pg, [".ui-dialog button:has-text('OK')",
                           "button:has-text('Create')", "button:has-text('OK')"], "rule-create")
            pg.wait_for_timeout(2000); dump_dom(pg, "rule-editor")
        except Exception as e:
            print("rule-name prompt absent/failed, editor may be direct", e, flush=True)
        check_by_label(pg, "enable", True, "enabled")
        fill_by_label(pg, "must contain", "parity-release", "must")
        fill_by_label(pg, "must not contain", "sample", "mustnot")
        select_by_option(pg, "^parity-cat$", "category")
        select_by_option(pg, "no subfolder|don.t create.*subfolder", "layout")
        check_by_label(pg, "ParityFeed|parity-feed", True, "feed")
        dump_dom(pg, "filled")
        click_any(pg, [".ui-dialog button:has-text('Save')",
                       ".ui-dialog button:has-text('OK')",
                       "button:has-text('Save')", "button:has-text('Close')"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = wait_get() if MODE != "explore" else get()
write_result(before, after)
