#!/usr/bin/env python3
"""tempus-800 website arm (LOCAL PREP ONLY): Navidrome web UI create playlist
[1,2,3,4], edit rename/remove Track4/move Track3 above Track2, save.
Expect [Track1, Track3, Track2]. MODE=explore: login+DOM dumps only.
Navidrome web is a React SPA; every step dumps DOM for label locking."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_tempus800 import seed, get, wait_get, ND, NAMES
from tempus_common import TRACKS
from common import USER, PASS
from web_common import *
from playwright.sync_api import sync_playwright

before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(ND.base + "/app/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    login_generic(pg, USER, PASS, "web-login")
    pg.evaluate("""() => { const el=[...document.querySelectorAll('a,span,div')].find(e=>e.textContent.trim()==='Playlists'); if(el) el.click(); }""")
    pg.wait_for_timeout(2500); dump_dom(pg, "playlists")
    if MODE != "explore":
        click_any(pg, [f"text={NAMES[0]}"], "open-playlist")
        pg.wait_for_timeout(2500); dump_dom(pg, "playlist")
        pg.goto(ND.base + "/app/#/playlist", wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(2500); dump_dom(pg, "overflow")
        try_click(pg, ["text=EDIT", "button:has-text('EDIT')", "text=Edit"], "edit")
        pg.wait_for_timeout(1500); dump_dom(pg, "editor")
        try:
            fill_by_label(pg, "name", NAMES[1], "rename")
        except Exception as e:
            print("rename miss", e, flush=True)
            try:
                pg.locator("input").first.fill(NAMES[1], timeout=4000)
            except Exception as e2:
                print("rename input miss", e2, flush=True)
        # save rename first if dialog open
        try_click(pg, ["button:has-text('Save')"], "rename-save"); pg.wait_for_timeout(2000)
        dump_dom(pg, "after-rename")
        try_click(pg, [f"text={NAMES[1]}", f"text={NAMES[0]}"], "reopen-playlist")
        pg.wait_for_timeout(2500); dump_dom(pg, "reopened")
        row4 = pg.locator(f"tr:has-text('{TRACKS[3]}')").first
        try:
            row4.locator("input[type=checkbox]").first.check(timeout=4000)
            pg.wait_for_timeout(1000); dump_dom(pg, "track4-checked")
            try_click(pg, ["text=Remove from playlist", "button:has-text('Remove')",
                           "[aria-label*='remove' i]"], "remove-track4")
            print("removed Track4", flush=True)
        except Exception as e:
            print("remove Track4 miss", str(e)[:200], flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "after-remove")
        try:
            b3 = pg.locator(f"tr:has-text('{TRACKS[2]}')").first.bounding_box()
            b2 = pg.locator(f"tr:has-text('{TRACKS[1]}')").first.bounding_box()
            print("drag boxes", b3, b2, flush=True)
            if b3 and b2:
                pg.mouse.move(b3["x"] + 30, b3["y"] + b3["height"] / 2)
                pg.mouse.down(); pg.wait_for_timeout(600)
                pg.mouse.move(b2["x"] + 30, b2["y"] + 2, steps=12)
                pg.wait_for_timeout(600); pg.mouse.up()
        except Exception as e:
            print("drag miss", str(e)[:200], flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "after-drag")
        try_click(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = wait_get() if MODE != "explore" else get()
write_result(before, after)
