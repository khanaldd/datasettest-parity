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
        # Rule fields/selects/feeds stay disabled+empty until rule row selected
        # (51395674860: selects disabled, Apply-to-Feeds empty, Save greyed).
        pg.mouse.click(315,170); pg.wait_for_timeout(2000)
        print("dialog inputs", pg.evaluate("""() => [...document.querySelectorAll('input,select,button')]
          .filter(e=>e.offsetParent!==null)
          .map(e=>({id:e.id,type:e.type||e.tagName,dis:e.disabled,val:e.value,
                    x:Math.round(e.getBoundingClientRect().x),y:Math.round(e.getBoundingClientRect().y)}))
          .filter(e=>e.x>240&&e.y>100)"""), flush=True)
        dump_dom(pg, "rule-selected")
        # Native coords fills (JS label fill crashes handler)
        for _xy,_val in [((690,198),"parity-release"),((690,225),"sample")]:
            pg.mouse.click(*_xy); pg.wait_for_timeout(400)
            pg.keyboard.type(_val, delay=30); pg.wait_for_timeout(400)
            print("typed",_val,"values",pg.evaluate(
              "() => [...document.querySelectorAll('input[type=text]')].filter(e=>e.offsetParent!==null).map(e=>e.value)"),flush=True)
        for _id,_lab in [("#assignCategoryCombobox","parity-cat"),
                         ("#contentLayoutCombobox","Don't create subfolder")]:
            try:
                print(_id,"disabled",pg.locator(_id).evaluate("s=>s.disabled"),flush=True)
                pg.locator(_id).select_option(label=_lab, timeout=8000)
                print(_id,"set",_lab,flush=True)
            except Exception as e: print("select miss",_id,str(e)[:300],flush=True)
        print("feed dom", pg.evaluate("() => document.body.innerText.slice(0,2000)"), flush=True)
        # Check ParityFeed inside Apply-Rule-to-Feeds box (x>430), not left list.
        print("feed check", pg.evaluate("""() => {
          const els=[...document.querySelectorAll('input[type=checkbox],label,span,div,td')];
          const t=els.filter(e=>e.offsetParent!==null&&e.textContent.trim()==='ParityFeed'
                                 &&e.getBoundingClientRect().x>430);
          if(!t.length) return 'not found';
          const r=t[0].getBoundingClientRect();
          return {x:Math.round(r.x),y:Math.round(r.y),tag:t[0].tagName}; }"""), flush=True)
        _fc=pg.evaluate("""() => {
          const els=[...document.querySelectorAll('label,span,div,td')];
          const t=els.filter(e=>e.offsetParent!==null&&e.textContent.trim()==='ParityFeed'
                                 &&e.getBoundingClientRect().x>430);
          if(!t.length) return null;
          const r=t[0].getBoundingClientRect();
          return [Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)]; }""")
        if _fc:
            pg.mouse.click(_fc[0]-25,_fc[1]); pg.wait_for_timeout(800)
            print("feed coords clicked",_fc,flush=True)
        dump_dom(pg, "filled")
        print("save state", pg.evaluate("""() => [...document.querySelectorAll('button,input')]
          .filter(e=>e.offsetParent!==null&&((e.textContent||'').trim()==='Save'||e.value==='Save'))
          .map(e=>({id:e.id,dis:e.disabled,x:Math.round(e.getBoundingClientRect().x),
                    y:Math.round(e.getBoundingClientRect().y),
                    w:Math.round(e.getBoundingClientRect().width),
                    h:Math.round(e.getBoundingClientRect().height)}))"""), flush=True)
        pg.mouse.click(640,743); pg.wait_for_timeout(1000)
        print("save coords clicked",flush=True)
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = wait_get() if MODE != "explore" else get()
write_result(before, after)
