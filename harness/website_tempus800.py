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
    try_click(pg, ["a:has-text('Playlists')", "text=Playlists"], "playlists")
    pg.wait_for_timeout(2000); dump_dom(pg, "playlists")
    if MODE != "explore":
        click_any(pg, ["button:has-text('Create')", "a:has-text('Create')",
                       "[aria-label*='create' i]"], "create")
        pg.wait_for_timeout(1500); dump_dom(pg, "create-dialog")
        fill_by_label(pg, "name", NAMES[0], "name")
        # Public toggle untouched for 800 (not part of goal).
        click_any(pg, ["button:has-text('Save')", "button:has-text('Create')",
                       "button[type=submit]"], "create-save")
        pg.wait_for_timeout(2000); dump_dom(pg, "created")
        # Add tracks from album page: select each track row, Add to playlist.
        try_click(pg, ["a:has-text('Albums')", "text=Albums"], "albums")
        pg.wait_for_timeout(2000)
        click_any(pg, ["text=Parity Album"], "album")
        pg.wait_for_timeout(2000); dump_dom(pg, "album")
        for t in TRACKS:
            # Track row checkbox/menu fallbacks; dump shows actual controls.
            row = pg.locator(f"tr:has-text('{t}')").first
            try:
                row.locator("input[type=checkbox]").first.check(timeout=3000)
                print("checked track", t, flush=True)
            except Exception as e:
                print("track checkbox miss", t, str(e)[:150], flush=True)
                try_click(pg, [f"tr:has-text('{t}') button"], f"track-menu-{t[-1]}")
                try_click(pg, ["text=Add to playlist"], f"add-to-{t[-1]}")
                try_click(pg, [f"text={NAMES[0]}"], f"choose-{t[-1]}")
            pg.wait_for_timeout(800)
        dump_dom(pg, "tracks-selected")
        if try_click(pg, ["button:has-text('Add to playlist')",
                          "[aria-label*='add to playlist' i]"], "add-selected"):
            pg.wait_for_timeout(1500); dump_dom(pg, "chooser")
            click_any(pg, [f"text={NAMES[0]}"], "choose-playlist")
            pg.wait_for_timeout(2000)
        # Edit playlist: rename, remove Track4, drag Track3 above Track2.
        try_click(pg, ["a:has-text('Playlists')", "text=Playlists"], "playlists2")
        pg.wait_for_timeout(2000)
        click_any(pg, [f"text={NAMES[0]}"], "open-playlist")
        pg.wait_for_timeout(2000); dump_dom(pg, "playlist")
        try_click(pg, ["button:has-text('Edit')", "[aria-label*='edit' i]",
                       "button:has-text('...')"], "edit")
        pg.wait_for_timeout(1500); dump_dom(pg, "editor")
        try:
            fill_by_label(pg, "name", NAMES[1], "rename")
        except Exception as e:
            print("rename field miss", e, flush=True)
        # Remove Track4 row via its remove/delete button.
        row4 = pg.locator(f"tr:has-text('{TRACKS[3]}'), li:has-text('{TRACKS[3]}')").first
        try:
            row4.locator("button").last.click(timeout=4000)
            print("removed Track4 via row button", flush=True)
        except Exception as e:
            print("remove Track4 miss (explore lock)", str(e)[:200], flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "after-remove")
        # Drag Track3 row above Track2 row (HTML5 drag fallback: mouse drag).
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
            print("drag miss (explore lock)", str(e)[:200], flush=True)
        pg.wait_for_timeout(1000); dump_dom(pg, "after-drag")
        try_click(pg, ["button:has-text('Save')", "button[type=submit]"], "save")
        pg.wait_for_timeout(3000); dump_dom(pg, "after")
    b.close()
after = wait_get() if MODE != "explore" else get()
write_result(before, after)
