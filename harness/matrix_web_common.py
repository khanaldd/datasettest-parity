#!/usr/bin/env python3
"""Element Web login helper for Team A matrix cases."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from web_common import dump_dom, try_click, fill_any

def login_element_web(pg, user, password, tag="web-login"):
    dump_dom(pg, tag + "-0")
    try_click(pg, ["text=Sign In", "button:has-text('Sign In')",
                   "a:has-text('Sign In')"], tag + "-signin")
    pg.wait_for_timeout(2500); dump_dom(pg, tag + "-form")
    # username may be plain localpart; Element Web accepts it for
    # configured homeserver in config.json
    fill_any(pg, ["input[name=username]", "input#mx_LoginForm_username",
                  "input[autocomplete=username]", "input[type=text]"],
             user, tag + "-user")
    fill_any(pg, ["input[name=password]", "input#mx_LoginForm_password",
                  "input[type=password]"], password, tag + "-pass")
    dump_dom(pg, tag + "-filled")
    try_click(pg, ["input[type=submit]", "button:has-text('Sign in')",
                   "button:has-text('Sign In')", "button:has-text('Log in')"],
              tag + "-submit")
    pg.wait_for_timeout(6000); dump_dom(pg, tag + "-after")
    # dismiss dialogs
    try_click(pg, ["[aria-label='Skip verification for now']"],
              tag + "-skip-verify", timeout=3000)
    pg.wait_for_timeout(3000); dump_dom(pg, tag + "-post-skip")
    for label in ("Skip", "Continue", "Got it", "Dismiss", "Later",
                  "I'll verify later", "Verify later"):
        try_click(pg, [f"text={label}"], tag + "-dismiss", timeout=1200)
    pg.wait_for_timeout(3000); dump_dom(pg, tag + "-ready")
