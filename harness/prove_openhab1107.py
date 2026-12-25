#!/usr/bin/env python3
"""openhab-1107: setpoint 70F (seeded as 21.111111 C, item unit C, display pattern F) -> 72F. Buggy 2.4.0 sends bare 72, server
stores 161.6F; fixed 2.6.0/website store 72F. Port 12122, OH2.4.0.
Dialog route unverified: dump dialog, try NumberPicker DPAD_UP x2, then
+/- buttons x2, then typed value; second route prefers typed/picker-swipe.
Method logged per arm; explore first."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from openhab_common import *
from openhab_common import _contains, _exact, _edits, _type_into, _bounds

PORT, LABEL = 12122, "Setpoint"
def normalize(raw):
    try:
        parts = str(raw).split(); v = float(parts[0])
        if len(parts) > 1 and "C" in parts[1] and "F" not in parts[1]:
            v = v * 9 / 5 + 32
        return {"fahrenheit": round(v, 1)}
    except Exception: return {"fahrenheit": raw}
CFG = dict(port=PORT, item="Thermostat_Setpoint", item_type="Number:Temperature",
           label=LABEL, seed_state="21.111111 °C", normalize=normalize,
           seed_norm={"fahrenheit": 70.0})

def _open_dialog(tag):
    r = dump(tag + "-setpoint0"); print("SETPOINT UI", texts(r), flush=True)
    rows = _contains(r, LABEL)
    if not rows: raise RuntimeError(f"setpoint row not found ui={texts(r)}")
    arrow = [n for n in nodes(r) if "number picker" in (n.get("content-desc") or "").lower()
             or (n.get("resource-id") or "").endswith("down_arrow")]
    tap_node(arrow[0] if arrow else rows[-1]); time.sleep(2)
    r = dump(tag + "-dialog"); print("DIALOG", texts(r), flush=True)
    return r

def _confirm(tag):
    r = dump(tag + "-confirm0")
    for ok in ("OK", "Set", "Done", "Apply"):
        if _exact(r, ok):
            tap_node(_exact(r, ok)[0]); time.sleep(2); dump(tag + "-confirmed"); return True
    return False

def _try_picker_keys(tag, r):
    pickers = [n for n in nodes(r) if "NumberPicker" in n.get("class", "")]
    if not pickers: return False
    tap_node(pickers[0]); time.sleep(1); dump(tag + "-picker-focus")
    for i in range(2):
        adb("shell", "input", "keyevent", "KEYCODE_DPAD_UP"); time.sleep(0.6)
        dump(tag + f"-picker-up{i}")
    return True

def _try_plus(tag, r):
    plus = [n for n in nodes(r) if n.get("text", "").strip() == "+"
            or "increase" in n.get("content-desc", "").lower()
            or "plus" in n.get("content-desc", "").lower()]
    if not plus: return False
    for i in range(2):
        tap_node(plus[0]); time.sleep(1); dump(tag + f"-plus{i}")
        r = dump(tag + f"-plus{i}b")
        plus = [n for n in nodes(r) if n.get("text", "").strip() == "+"] or plus
    return True

def _try_typed(tag, r):
    edits = _edits(r)
    if not edits:
        vals = [n for n in nodes(r) if n.get("text", "").strip() in ("70", "70 °F", "70.0")]
        if vals:
            tap_node(vals[0]); time.sleep(1); r = dump(tag + "-typed0"); edits = _edits(r)
    if not edits: return False
    # Long-press select-all does not clear NumberPicker input
    # (51747138645: field stayed 50, SET sent 50 C). Ctrl+A + type,
    # Enter commits typed text into picker value before SET.
    tap_node(edits[0]); time.sleep(1)
    adb("shell", "input", "keycombination", "113", "29"); time.sleep(0.5)
    adb("shell", "input", "text", "72"); time.sleep(0.5)
    r = dump(tag + "-typed")
    vals = [(n.get("text") or "") for n in _edits(r)]
    print("picker field after type", vals, flush=True)
    if not any(v.strip().startswith("72") for v in vals):
        adb("shell", "input", "keyevent", "KEYCODE_MOVE_END")
        for _ in range(4):
            adb("shell", "input", "keyevent", "KEYCODE_DEL")
        adb("shell", "input", "text", "72"); time.sleep(0.5)
        r = dump(tag + "-typed2")
        vals = [(n.get("text") or "") for n in _edits(r)]
        print("picker field after del-type", vals, flush=True)
        if not any(v.strip().startswith("72") for v in vals): return False
    adb("shell", "input", "keyevent", "KEYCODE_ENTER"); time.sleep(1)
    dump(tag + "-typed-committed"); return True

def _try_picker_swipe(tag, r):
    pickers = [n for n in nodes(r) if "NumberPicker" in n.get("class", "")]
    if not pickers: return False
    x1, y1, x2, y2 = _bounds(pickers[0]); cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    for i in range(2):  # swipe up = next higher value on a wheel picker
        adb("shell", "input", "swipe", str(cx), str(cy + 80), str(cx), str(cy - 80), "250")
        time.sleep(1); dump(tag + f"-picker-swipe{i}")
    return True

def _try_increment(tag, r):
    # dialog opens at 50 (51308629035); button below input = value+1
    for i in range(22):
        r = dump(tag + f"-inc{i}")
        vals = [n for n in nodes(r) if (n.get("resource-id") or "").endswith("numberpicker_input")]
        cur = int(vals[0].get("text", "50")) if vals else 50 + i
        if cur >= 72: break
        btn = [n for n in nodes(r) if n.get("text", "").strip() == str(cur + 1)
               and "Button" in n.get("class", "")]
        if not btn: return False
        tap_node(btn[0]); time.sleep(0.7)
    dump(tag + "-inc-done"); return True

def do_task(tag, second=False):
    r = _open_dialog(tag)
    order = ([("increment", _try_increment)] if second else
             [("typed", _try_typed), ("increment", _try_increment)])
    for name, fn in order:
        r = dump(tag + "-dialog-try-" + name)
        if fn(tag, r):
            _confirm(tag)
            return name + ("(second-route)" if second else "")
    raise RuntimeError(f"no setpoint mechanism worked ui={texts(r)}")
def wait_thing(timeout=600):
    """Nest binding installs from the offline kar after first boot;
    wait until the thermostat thing exists so the item-channel link
    (unit anchor) is active before seeding/arms."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            code, body = http(PORT, "GET",
                "/rest/things/nest:thermostat:parity_account:parity_thermostat")
            print("thing poll", code, body[:300], flush=True)
            if code == 200 and "set_point" in body:
                return
        except Exception as e:
            print("thing poll err", repr(e), flush=True)
        time.sleep(10)
    raise RuntimeError("nest thermostat thing not ready (binding install?)")

if __name__ == "__main__":
    wait_server(PORT, CFG["item"]); wait_thing(); run_arms(CFG, do_task)
