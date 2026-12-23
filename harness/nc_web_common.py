#!/usr/bin/env python3
"""Nextcloud web helpers for Team A."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from web_common import dump_dom, try_click

def dismiss_nc_wizard(pg, tag="nc-wizard"):
    for i in range(3):
        dump_dom(pg, f"{tag}-{i}")
        if try_click(pg, ["[aria-label='Close']"], f"{tag}-close-{i}", timeout=1500):
            pg.wait_for_timeout(1500)
        else:
            break
    dump_dom(pg, tag + "-done")
