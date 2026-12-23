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
        # Native fill: JS value+change crashes handler (51357874692)
        pg.mouse.click(640,440); pg.wait_for_timeout(500)
        pg.keyboard.type("parity-rule", delay=50)
        pg.wait_for_timeout(500)
        pg.mouse.click(640,475); pg.wait_for_timeout(500)
        print("ok coords clicked", flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "rule-editor")
        # Native coords fills (JS label fill crashes handler)
        for _xy,_val in [((690,198),"parity-release"),((690,225),"sample")]:
            pg.mouse.click(*_xy); pg.wait_for_timeout(400)
            pg.keyboard.type(_val, delay=30); pg.wait_for_timeout(400)
        print("selects", pg.evaluate("() => [...document.querySelectorAll('select')].map(s=>({id:s.id,opts:[...s.options].map(o=>o.text)}))"), flush=True)
        for _sel,_lab in [("select","parity-cat")]:
            pass
        _sels=pg.locator("select:visible")
        for _i in range(_sels.count()):
            try:
                _opts=_sels.nth(_i).evaluate("s=>[...s.options].map(o=>o.text)")
                print("select",_i,_opts,flush=True)
                if "parity-cat" in _opts: _sels.nth(_i).select_option(label="parity-cat")
                if any("subfolder" in o.lower() for o in _opts):
                    _tgt=[o for o in _opts if "don" in o.lower() and "subfolder" in o.lower()]
                    if _tgt: _sels.nth(_i).select_option(label=_tgt[0])
            except Exception as e: print("select miss",_i,str(e)[:200],flush=True)
        print("feed dom", pg.evaluate("() => document.body.innerText.slice(0,2000)"), flush=True)
        try: pg.click("text=ParityFeed", timeout=4000)
        except Exception as e: print("feed click miss",str(e)[:200],flush=True)
        dump_dom(pg, "filled")
        click_any(pg, [".ui-dialog button:has-text('Save')",
                       ".ui-dialog button:has-text('OK')",
                       "button:has-text('Save')", "button:has-text('Close')"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = wait_get() if MODE != "explore" else get()
write_result(before, after)
