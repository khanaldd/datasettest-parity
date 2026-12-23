#!/usr/bin/env python3
"""openhab-1658: Color slider brightness 80->~45. Buggy 2.10.3 sends float
percent, hue/sat wiped to 0,0; fixed 2.11.0/website preserve 120,100.
Port 12121, OH2.4.0. Primary: DPAD_LEFT with API feedback; fallback
tap-at-45%-of-track (old SeekBar may only send on touch release).
Second route: tap-fraction first."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from openhab_common import *
from openhab_common import _contains, _exact, _edits, _type_into, _bounds

PORT, LABEL = 12121, "Parity Lamp"
def parse(raw):
    try:
        h, s, b = [float(x) for x in str(raw).split(",")]
        return int(round(h)), int(round(s)), b
    except Exception: return None
def normalize(raw):
    p = parse(raw)
    return {"hue": p[0], "saturation": p[1]} if p else {"hue": raw, "saturation": raw}
CFG = dict(port=PORT, item="ParityLamp", item_type="Color", label=LABEL,
           seed_state="120,100,80", normalize=normalize,
           seed_norm={"hue": 120, "saturation": 100})
def poll(): return get_raw(PORT, "ParityLamp")
def at_target(raw):
    p = parse(raw); return bool(p) and 35 <= p[2] <= 55
def do_task(tag, second=False):
    if second:
        slider_tap_fraction(tag, LABEL, 0.45); return "tap-45pct(second-route)"
    # 51304697769 keys+tap preserved hue (integer send); bug is slider
    # drag sending float percent. Drag thumb 80% -> 45%.
    slider_drag(tag, LABEL, 0.80, 0.45); time.sleep(3)
    print("after drag raw", poll(), flush=True)
    return "drag-80-to-45"
if __name__ == "__main__": run_arms(CFG, do_task)
