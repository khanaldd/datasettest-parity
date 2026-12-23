#!/usr/bin/env python3
"""squeezer-694 prove (LOCAL PREP ONLY, not run, NOT PROVEN). Tier B 6-9.
Settings>Alarm Clock route ONLY: add 9:00 alarm. Buggy saves 540s,
fixed/website 32400s. Alarms cleared via JSON-RPC before each arm."""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa: F401,F403
from api import Client, wait_health

PORT, SLIM_PORT = 12805, 12806
BASE, APP_URL = f"http://127.0.0.1:{PORT}", f"http://10.0.2.2:{PORT}"

def rpc(player, cmd):
    c = Client(BASE); wait_health(c, "/", want=(200, 302, 401))
    code, out = c.json("POST", "/jsonrpc.js",
                       {"id": 1, "method": "slim.request", "params": [player, cmd]})
    print("rpc", cmd, code, str(out)[:800], flush=True)
    return out

def player_id(timeout=120):
    # Poll: squeezelite registers with LMS asynchronously after compose
    # up; a single immediate query raced it even once the player ran.
    t0 = time.time()
    while True:
        out = rpc("", ["players", "0", "10"])
        players = (out or {}).get("result", {}).get("players_loop", [])
        print("players", players, flush=True)
        if players:
            return players[0].get("playerid")
        if time.time() - t0 > timeout:
            raise RuntimeError("seed gate: no squeezelite player connected "
                               "to LMS in 120s (player env/docker logs)")
        time.sleep(5)

def seed():
    pid = player_id()
    out = rpc(pid, ["alarms", "0", "10", "filter:all"])
    for a in (out or {}).get("result", {}).get("alarms_loop", []):
        rpc(pid, ["alarm", "delete", f"id:{a.get('id')}"])
    return get(pid)

def get(pid=None):
    pid = pid or player_id()
    out = rpc(pid, ["alarms", "0", "10", "filter:all"])
    alarms = (out or {}).get("result", {}).get("alarms_loop", [])
    times = [a.get("time") for a in alarms]
    print("SQUEEZER GET", pid, alarms, flush=True)
    return {"alarm_time_s": int(times[0]) if times else None}

def do_task(tag, second=False):
    # 51305774050: connected, Tips dialog (OK button1) blocks Settings.
    for i in range(4):
        r = dump(tag + f"-tips{i}"); print("SQUEEZER HOME", texts(r), flush=True)
        r = dismiss_dialogs(r, tag)
        if exact_nodes(r, "OK") and find(r, substr="Tips"):
            tap_any(["button1"], ["OK"], tag + "-tips-ok"); time.sleep(2); continue
        break
    if not exact_nodes(r, "Settings"):
        try_tap([], ["More options"], tag + "-overflow"); time.sleep(2)
        r = dump(tag + "-overflow-menu"); print("SQUEEZER MENU", texts(r), flush=True)
    tap_any([], ["Settings"], tag + "-settings"); time.sleep(2); dump(tag + "-settings-open")
    tap_any([], ["Alarm Clock", "Alarm clock", "Alarms"], tag + "-alarm-clock")
    time.sleep(2); dump(tag + "-alarms")
    tap_any(["add", "new"], ["Add alarm", "New alarm", "Add", "+"], tag + "-add")
    time.sleep(2); dump(tag + "-picker")
    # 24h picker: set hour 9, minute 00 (explore-lock picker shape)
    for lab, name in [("9", "hour9"), ("00", "min00")]:
        try_tap([], [lab], tag + "-" + name); time.sleep(1)
    dump(tag + "-before-save")
    tap_any([], ["OK", "Save", "Done", "Set"], tag + "-ok")
    time.sleep(3); dump(tag + "-after-save")

def squeezer_setup(tag):
    # 51294083700: generic setup typed full URL ("Please enter a valid
    # address") and filled parity credentials though LMS auth is off.
    r = dump(tag + "-sq0"); print("SQUEEZER SETUP UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    # 51299162195: label-nearest typed into username, address stayed empty
    # ("Please enter a valid address"). Address rid is known: use it.
    for attempt, yoff in enumerate((0, 40, -40)):
        r = dump(tag + f"-addr-probe{attempt}")
        hit = find(r, rid="server_address")
        if not hit: raise RuntimeError(f"squeezer: no server_address ui={texts(r)}")
        x, y = center(hit[0]); adb("shell", "input", "tap", str(x), str(y + yoff)); time.sleep(0.8)
        # Focus lands on username (51302804402 focused=true there).
        # Walk focus up until server_address is focused.
        for fk in range(4):
            rr = dump(tag + f"-focus{attempt}-{fk}")
            foc = [n.get("resource-id") for n in nodes(rr) if n.get("focused") == "true"]
            print("squeezer focused", foc, flush=True)
            if any("server_address" in (f or "") for f in foc): break
            adb("shell", "input", "keyevent", "19"); time.sleep(0.6)  # DPAD_UP
        clear_field(); type_value(f"10.0.2.2:{PORT}"); time.sleep(0.5)
        r = dump(tag + f"-addr-check{attempt}")
        vals = {n.get("resource-id"): n.get("text") for n in nodes(r) if "EditText" in n.get("class", "")}
        print("squeezer addr check", attempt, vals, flush=True)
        if any(v == f"10.0.2.2:{PORT}" and "server_address" in (k or "") for k, v in vals.items()):
            break
        # clear wrong field (username) before retry
        for n in nodes(r):
            if "username" in (n.get("resource-id") or "") and n.get("text"):
                tap_node(n); time.sleep(0.5); clear_field()
    else:
        raise RuntimeError("squeezer setup gate: address never landed in server_address field")
    # username/password intentionally left blank (no LMS auth configured)
    hide_kb(); dump(tag + "-sq-filled")
    tap_any(["connect"], ["CONNECT", "Connect"], tag + "-connect")
    time.sleep(6); r = dump(tag + "-sq-connected")
    print("SQUEEZER CONNECTED UI", texts(r), flush=True)
    r = dismiss_dialogs(r, tag)
    flat = " ".join((n.get("text") or "") for n in nodes(r))
    if "valid address" in flat:
        raise RuntimeError(f"setup gate: Squeezer rejected host:port address ui={texts(r)}")
    if "Disconnected" in flat and "Name or IP" in flat:
        raise RuntimeError(f"setup gate: Squeezer still disconnected on server screen ui={texts(r)}")

def arm(apk, tag, second=False):
    before = seed(); print(tag, "before", before, flush=True)
    pkg = install_discover(apk, tag, "uk.org.ngo.squeezer")
    launch(pkg, tag)
    squeezer_setup(tag); time.sleep(5); dump(tag + "-ready")
    do_task(tag, second=second); time.sleep(3)
    after = get(before["playerid"]); print(tag, "after", after, flush=True)
    return {"tag": tag, "before": before, "after": after}

if __name__ == "__main__":
    run_main(arm)
