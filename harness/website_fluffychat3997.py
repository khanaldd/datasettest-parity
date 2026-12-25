#!/usr/bin/env python3
"""fluffychat-3997 website: Element Web forward thread reply to same room.
51733770287 room text click timed out (recovery banner). Fix: Not now +
aria-label room, thread panel, hover options, Forward dialog."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_fluffychat3997 import seed, get, PORT, WEB_PORT, BODY
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from matrix_web_common import login_element_web
from playwright.sync_api import sync_playwright
WEB = f'http://127.0.0.1:{WEB_PORT}'
before = seed(); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_element_web(pg, USER, PASS, "web-login")
    if MODE != "explore":
        try_click(pg, ["button:has-text('Not now')", "text=Not now"],
                  "dismiss-notnow")
        pg.wait_for_timeout(1500)
        click_any(pg, ["[aria-label='Open room Parity 3997']",
                       "text=Parity 3997"], "step0-room")
        pg.wait_for_timeout(3500); dump_dom(pg, 'step0-room')
        # open thread from root message replies link / thread button
        clicked = try_click(pg, ["text=1 reply", "text=replies",
                                 "[aria-label*='thread' i]",
                                 "button:has-text('Thread')"], "step1-thread")
        pg.wait_for_timeout(3000); dump_dom(pg, "step1-thread")
        # hover the thread reply to reveal options, open its menu
        try:
            pg.locator(f"text={BODY}").last.hover(timeout=5000)
            print("hovered reply", flush=True)
        except Exception as e:
            print("hover miss", e, flush=True)
        pg.wait_for_timeout(1500); dump_dom(pg, "step2-hover")
        try:
            pg.locator("[aria-label='Options']:visible").last.click(timeout=5000)
            print("clicked step2-options last-visible", flush=True)
        except Exception as e:
            print("options miss", str(e)[:200], flush=True)
        pg.wait_for_timeout(2000); dump_dom(pg, "step2-menu")
        click_any(pg, ["text=Forward"], "step3-forward")
        pg.wait_for_timeout(2500); dump_dom(pg, "step3-dialog")
        dump_dom(pg, "before-save")
        click_any(pg, ["[aria-label='Open room Parity 3997']",
                       "text=Parity 3997"], "step4-room")
        pg.wait_for_timeout(2000); dump_dom(pg, "step4-picked")
        try_click(pg, ["button:has-text('Forward')",
                       "button:has-text('Send')"], "step5-send")
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
