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
    pg.mouse.click(1240,45); pg.wait_for_timeout(2000)
    print("rss tab coords clicked", flush=True)
    pg.wait_for_timeout(2000); dump_dom(pg, "rss")
    try_click(pg, ["button:has-text('RSS Downloader')", "text=RSS Downloader",
                   "#rssDownloaderButton"], "rss-downloader")
    pg.wait_for_timeout(2000); dump_dom(pg, "downloader")
    if MODE != "explore":
        click_any(pg, ["button:has-text('New rule')", "button:has-text('Add rule')",
                       "text=New rule", "#newRuleButton"], "new-rule")
        pg.wait_for_timeout(1500); dump_dom(pg, "rule-dialog")
        # Rule-name prompt dialog first in stock WebUI, then editor dialog.
        # New rule name dialog (51349401932 screenshot)
        print("rule name fill", pg.evaluate("""()=>{const ins=[...document.querySelectorAll('input')].filter(e=>e.offsetParent&&e.type=='text');
          const el=ins[ins.length-1]; if(el){el.focus(); el.value='parity-rule';
          el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true}));}
          return ins.map(e=>e.id);}"""), flush=True)
        pg.keyboard.type(""); pg.wait_for_timeout(500)
        click_any(pg, ["button:has-text('OK')"], "rule-create")
        pg.wait_for_timeout(2000); dump_dom(pg, "rule-editor")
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
