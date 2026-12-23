#!/usr/bin/env python3
"""openhab-3530 website: BasicUI slider to max (End key) -> state 1."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from website_common import run_website, slider_keyboard
from prove_openhab3530 import CFG
if __name__ == "__main__":
    run_website(CFG, lambda pg, dom: slider_keyboard(pg, dom, 10, end=True))
