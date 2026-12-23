#!/usr/bin/env python3
"""Nextcloud web helpers for Team A."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from web_common import dump_dom

def dismiss_nc_wizard(pg, tag="nc-wizard"):
    # First-run wizard X is at ~(919,191) in 1280x900 screenshots. Clicking
    # it once transitions to a blue splash; wait for calendar UI, do not
    # click again (second click lands on splash / reopens).
    dump_dom(pg, tag + "-0")
    try:
        body = pg.inner_text("body", timeout=2000)
    except Exception:
        body = ""
    if "collaboration platform" in body or "What's new" in body:
        pg.mouse.click(919, 191)
        pg.wait_for_timeout(4000)
    dump_dom(pg, tag + "-done")
