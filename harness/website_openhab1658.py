#!/usr/bin/env python3
"""openhab-1658 website: BasicUI slider Home+45xArrowRight -> 120,100,~45."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from website_common import run_website, slider_keyboard
from prove_openhab1658 import CFG
if __name__ == "__main__":
    run_website(CFG, lambda pg, dom: slider_keyboard(pg, dom, 45, end=False))
