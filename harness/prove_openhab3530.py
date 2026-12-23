#!/usr/bin/env python3
"""openhab-3530: slider min0/max1/step0.1 to max. Buggy 3.8.0 sends
0.90000004 (float valueTo), fixed 3.9.0/website send 1. Port 12120, OH4.1.0.
Primary gesture: DPAD_RIGHT increments to clamp; fallback drag to end.
Second route: drag first. Explore mode = buggy x1, dumps everywhere."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from openhab_common import *

PORT, ITEM, LABEL = 12120, "Test Item", "Test Item"
def normalize(raw):
    try: return {"state": round(float(str(raw).split()[0]), 8)}
    except Exception: return {"state": raw}
CFG = dict(port=PORT, item="Test_Item", item_type="Number", label=LABEL,
           seed_state="0", normalize=normalize, seed_norm={"state": 0.0})
def poll(): return get_raw(PORT, "Test_Item")
def at_max(raw):
    try: return float(str(raw).split()[0]) >= 0.9
    except Exception: return False
def do_task(tag, second=False):
    if second:
        slider_drag(tag, LABEL, 0.02, 0.99); return "drag-to-end(second-route)"
    if slider_keys(tag, LABEL, "RIGHT", 15, poll, at_max):
        return "dpad-right-clamp"
    print("keys did not reach max, drag fallback", flush=True)
    slider_drag(tag, LABEL, 0.5, 0.99); return "dpad-right+drag-fallback"
if __name__ == "__main__": run_arms(CFG, do_task)
