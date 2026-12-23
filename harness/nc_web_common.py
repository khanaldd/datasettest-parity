#!/usr/bin/env python3
"""Nextcloud web helpers for Team A."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from web_common import dump_dom

def dismiss_nc_wizard(pg, tag="nc-wizard"):
    # First-run wizard X is at ~(919,191) in 1280x900 screenshots; aria Close
    # selector matched hidden header controls first, so click coordinate.
    for i in range(3):
        dump_dom(pg, f"{tag}-{i}")
        try:
            body = pg.inner_text("body", timeout=2000)
        except Exception:
            body = ""
        if "collaboration platform" not in body and "What's new" not in body:
            break
        pg.mouse.click(919, 191)
        pg.wait_for_timeout(2000)
    dump_dom(pg, tag + "-done")
