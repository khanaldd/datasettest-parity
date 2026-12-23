#!/usr/bin/env python3
"""squeezer694 website (LOCAL PREP ONLY, not run, NOT PROVEN). LMS web Settings>Player>Alarm Clock add 9:00; expect 32400.
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_squeezer694 import seed, get, PORT, BASE, player_id
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

WEB = BASE
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    try: login_generic(pg, USER, PASS, "web-login")
    except Exception as e: print("login miss (explore)", e, flush=True)
    if MODE != "explore":
        pid = player_id()
        for url in [f"/settings/player/alarm.html?playerid={pid}",
                    f"/plugins/Alarm/settings/alarm.html?playerid={pid}",
                    f"/settings/player/basic.html?playerid={pid}",
                    f"/settings/index.html?player={pid}"]:
            pg.goto(WEB + url, wait_until="networkidle", timeout=90000)
            pg.wait_for_timeout(3000); dump_dom(pg, "settings-direct")
            body = pg.inner_text("body")
            print("SETTINGS BODY", body[:2000], flush=True)
            for fr in pg.frames:
                try: print("FRAME", fr.url, fr.inner_text("body")[:1500], flush=True)
                except Exception as e: print("frame miss", e, flush=True)
            links = pg.eval_on_selector_all("a", "els => els.map(e => [e.innerText, e.href])")
            print("LINKS", links[:60], flush=True)
            if "Alarm" in body: break
        try_click(pg, ['text=Player'], "step1")
        pg.wait_for_timeout(2000); dump_dom(pg, "player-page")
        print("PLAYER BODY", pg.inner_text("body")[:2000], flush=True)
        try_click(pg, ['text=Alarm Clock', 'text=Alarms'], "step2")
        pg.wait_for_timeout(2000); dump_dom(pg, "alarm-page")
        print("ALARM BODY", pg.inner_text("body")[:3000], flush=True)
        dump_dom(pg, "before-save")
        try_click(pg, ['text=Add alarm', "button:has-text('Add')",
                       "input[value*='Add' i]"], "step3")
        pg.wait_for_timeout(2000); dump_dom(pg, "alarm-form")
        print("ALARM FORM BODY", pg.inner_text("body")[:3000], flush=True)
        try: fill_any(pg, ["input[name*='time' i]", "input[type='time']"], '09:00', "step4")
        except Exception as e: print("fill miss", e, flush=True)
        try_click(pg, ["button:has-text('Save')", "button:has-text('Apply')",
                       "input[type='submit']"], "step5")
        pg.wait_for_timeout(3000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
