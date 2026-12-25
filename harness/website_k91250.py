#!/usr/bin/env python3
"""k9-1250 Roundcube reply website (LOCAL PREP ONLY, not run, NOT PROVEN).
Explore: DOM dumps only. before-save/after-save dumps around save."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from prove_k91250 import seed, get, PORT
from common import USER, PASS
from web_common import *  # noqa: F401,F403
from playwright.sync_api import sync_playwright
WEB = f"http://127.0.0.1:{PORT+1}/"
before = seed(); print("website before", str(before)[:900], flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(WEB, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(3000); dump_dom(pg, "landing")
    # Roundcube 1.6 explicit ids, generic fallback.
    try:
        fill_any(pg, ["#rcmloginuser", "input[name=_user]"], USER, "web-user")
        fill_any(pg, ["#rcmloginpwd", "input[name=_pass]"], PASS, "web-pass")
        click_any(pg, ["#rcmloginsubmit", "input[type=submit]"], "web-submit")
        pg.wait_for_timeout(4000); dump_dom(pg, "web-after-login")
    except Exception as e:
        print("roundcube login miss, generic fallback", e, flush=True)
        login_generic(pg, USER, PASS, "web-login")
    if MODE != "explore":
        try_click(pg, ["text=Inbox", "text=INBOX"], "inbox"); pg.wait_for_timeout(3000); dump_dom(pg, "inbox")
        try_click(pg, ["text=Parity original 1250"], "msg"); pg.wait_for_timeout(2000); dump_dom(pg, "msg")
        try_click(pg, ["a.button.reply", "#messagetoolbar a.reply",
                       "button:has-text('Reply')", "[title='Reply']",
                       "[title*='Reply' i]", "text=Reply"], "reply")
        pg.wait_for_timeout(3000); dump_dom(pg, "composer")
        try:
            fill_any(pg, ["#composebody", "textarea[name=_message]"],
                     "Parity reply 1250", "body")
        except Exception:
            fill_by_label(pg, "body|message|compose", "Parity reply 1250", "body")
        dump_dom(pg, "before-save")
        try_click(pg, ["a.button.send", "#composeheaders + * a.send",
                       "button:has-text('Send')", "[title='Send']",
                       "[title*='Send' i]", "text=Send"], "send")
        pg.wait_for_timeout(5000); dump_dom(pg, "after-save")
    b.close()
after = get(); write_result(before, after)
