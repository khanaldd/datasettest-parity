#!/usr/bin/env python3
"""tempus-969 website arm (LOCAL PREP ONLY): Navidrome web add Track2+Track3
to seeded public playlist without touching visibility. Expect public=true.
MODE=explore: login+DOM dumps only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_tempus969 import seed, get, wait_get, ND, NAME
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
    try_click(pg, ["a:has-text('Albums')", "text=Albums"], "albums")
    pg.wait_for_timeout(2000); dump_dom(pg, "albums")
    if MODE != "explore":
        click_any(pg, ["text=Parity Album"], "album")
        pg.wait_for_timeout(2000); dump_dom(pg, "album")
        for t in TRACKS[1:3]:
            row = pg.locator(f"tr:has-text('{t}')").first
            try:
                row.locator("input[type=checkbox]").first.check(timeout=3000)
                print("checked track", t, flush=True)
            except Exception as e:
                print("track checkbox miss", t, str(e)[:150], flush=True)
                try_click(pg, [f"tr:has-text('{t}') button"], f"track-menu-{t[-1]}")
                pg.wait_for_timeout(1000); dump_dom(pg, f"menu-{t[-1]}")
                try_click(pg, ["text=Add to playlist"], f"add-to-{t[-1]}")
                pg.wait_for_timeout(1000)
                try_click(pg, [f"text={NAME}"], f"choose-{t[-1]}")
                pg.wait_for_timeout(1500)
        dump_dom(pg, "selected")
        added = False
        try:
            pg.locator("button[aria-label='Add to Playlist']").last.click(timeout=5000)
            added = True; print("clicked Add to Playlist aria (selected)", flush=True)
        except Exception as e:
            print("aria add miss", str(e)[:200], flush=True)
        if added or try_click(pg, ["button:has-text('Add to playlist')"], "add-selected"):
            pg.wait_for_timeout(1500); dump_dom(pg, "chooser")
            try:
                pg.locator("[role='dialog'] input[type='checkbox']").first.check(timeout=5000)
            except Exception as e:
                print("dialog checkbox miss", str(e)[:160], flush=True)
                pg.locator(f"label:has-text('{NAME}')").last.click(timeout=5000)
            print("chose playlist in dialog", flush=True); pg.wait_for_timeout(1000)
            dump_dom(pg, "chooser-picked")
            try_click(pg, ["button:text-is('ADD')", "button:text-is('Add')", "[role='dialog'] button:has-text('ADD')"], "chooser-add")
            pg.wait_for_timeout(2000)
        try_click(pg, ["a:has-text('Playlists')", "text=Playlists"], "playlists")
        pg.wait_for_timeout(2000)
        try_click(pg, [f"text={NAME}"], "open-playlist")
        pg.wait_for_timeout(2000); dump_dom(pg, "after")
    b.close()
after = wait_get() if MODE != "explore" else get()
write_result(before, after)
