#!/usr/bin/env python3
"""element-1506 website: Element Web mention paritybot ': parity hello'.
51733742088 fill_any+click gave body ': parity hello@par' (mention never
selected). Fix: real keyboard typing, wait for autocomplete, click it."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_element1506 import seed, get, PORT, WEB_PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from matrix_web_common import login_element_web
from playwright.sync_api import sync_playwright
WEB = f'http://127.0.0.1:{WEB_PORT}'
before = seed("website"); print("website before", before, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB + "/", wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    login_element_web(pg, USER, PASS, "web-login")
    if MODE != "explore":
        # 51759078422: Skip -> "Are you sure?" -> Skip again
        for _ in range(7):
            if pg.locator("[aria-label='Open room Parity 1506 website']").count():
                break
            if pg.locator("input[type=password]").count():
                try:
                    pg.fill("input[type=password]", PASS, timeout=3000)
                    print("filled identity password", flush=True)
                except Exception as e:
                    print("identity password fill miss", str(e)[:150], flush=True)
            try_click(pg, ["button:has-text('Not now')", "text=Not now",
                           ':text-is("Skip")', "text=Skip", "text=Can't confirm?", ':text-is("Continue")', "text=Reset", "text=Reset identity"], "dismiss-skip")
            pg.wait_for_timeout(2500)
        dump_dom(pg, "post-login")
        click_any(pg, ["[aria-label='Open room Parity 1506 website']",
                       "text=Parity 1506 website"], "step0-room")
        pg.wait_for_timeout(3000); dump_dom(pg, 'step0-room')
        click_any(pg, ["[contenteditable='true']", "textarea",
                       ".mx_BasicMessageComposer_input"], "step1-composer")
        pg.keyboard.type("@par", delay=120)
        pg.wait_for_timeout(3000); dump_dom(pg, "step2-suggest")
        clicked = try_click(pg, [".mx_Autocomplete_Completion",
                                 "[role='option']:has-text('paritybot')",
                                 "text=paritybot"], "step3-mention")
        if not clicked:
            pg.keyboard.press("Tab")
        pg.wait_for_timeout(1500); dump_dom(pg, "step3-picked")
        pg.keyboard.type("parity hello", delay=60)  # mention inserts "paritybot: " (51736203078)
        pg.wait_for_timeout(1000); dump_dom(pg, "before-save")
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(4000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
