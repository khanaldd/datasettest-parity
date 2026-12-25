#!/usr/bin/env python3
"""nextcloud-deck-204 website oracle: seed card (due 14:30 UTC) in
Stack A, drag it to Stack B in Deck web UI; duedate must stay 14:30."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from prove_nextclouddeck204 import seed, get, PORT, BASE
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright

before = seed(with_card=True); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 900})
    pg.goto(BASE + "/login", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); login_generic(pg, USER, PASS, "web-login")
    pg.goto(BASE + "/apps/deck/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(4000); dump_dom(pg, "boards")
    try_click(pg, ["text=Parity Deck 204"], "board"); pg.wait_for_timeout(4000)
    dump_dom(pg, "board")
    dump_dom(pg, "before-save")
    card = pg.locator("text=Parity card 204").first
    stackb = pg.locator("text=Stack B").first
    try:
        cb = card.bounding_box(); sb = stackb.bounding_box()
        print("drag boxes", cb, sb, flush=True)
        if cb and sb:
            pg.mouse.move(cb["x"] + cb["width"] / 2, cb["y"] + cb["height"] / 2)
            pg.mouse.down(); pg.wait_for_timeout(1000)
            pg.mouse.move(sb["x"] + sb["width"] / 2, sb["y"] + 220, steps=30)
            pg.wait_for_timeout(1000); pg.mouse.up()
    except Exception as e:
        print("drag fail", e, flush=True)
    pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    print("after drag state", get(), flush=True)
    if get().get("stack") != "Stack B":
        # Retry with HTML5 drag events via Playwright drag_to.
        print("mouse drag did not move; trying drag_to", flush=True)
        try:
            pg.locator("text=Parity card 204").first.drag_to(
                pg.locator("text=Stack B").first, timeout=10000)
        except Exception as e:
            print("drag_to fail", e, flush=True)
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save-retry")
        print("after retry state", get(), flush=True)
    b.close()
after = get(); write_result(before, after)
