"""Matrix/Synapse helpers for batch8 (LOCAL PREP ONLY, not run, NOT PROVEN).
Made-up accounts only; access tokens in memory, never printed."""
import time, urllib.parse
from common import *  # noqa: F401,F403
from common import USER, PASS
from api import Client, wait_health

BOT = "paritybot"
_toks = {}

def mx(port):
    c = Client(f"http://127.0.0.1:{port}")
    wait_health(c, "/_matrix/client/versions", want=(200,))
    return c

def _auth(c, user):
    if user in _toks:
        c.headers["Authorization"] = "Bearer " + _toks[user]; return _toks[user]
    # register (open registration seeded) else login; shapes explore-locked
    for path, body in [
        ("/_matrix/client/v3/register",
         {"username": user, "password": PASS, "auth": {"type": "m.login.dummy"}}),
        ("/_matrix/client/v3/login",
         {"type": "m.login.password", "identifier": {"type": "m.id.user", "user": user},
          "password": PASS}),
        ("/_matrix/client/r0/register",
         {"username": user, "password": PASS, "auth": {"type": "m.login.dummy"}}),
        ("/_matrix/client/r0/login",
         {"type": "m.login.password", "user": user, "password": PASS})]:
        code, out = c.json("POST", path, body)
        print("matrix auth", user, path, code,
              list(out) if isinstance(out, dict) else type(out), flush=True)
        if isinstance(out, dict) and out.get("access_token"):
            _toks[user] = out["access_token"]
            c.headers["Authorization"] = "Bearer " + _toks[user]
            return _toks[user]
    raise RuntimeError(f"matrix auth gate for {user}: enable registration/admin seed")

def user_client(port, user=USER):
    c = mx(port); _auth(c, user); return c

def _mx(c, method, path, body=None):
    """v3 with r0 fallback (synapse v1.21 element-1506: v3 404)."""
    code, out = c.json(method, path, body)
    if code == 404 and "/v3/" in path:
        code, out = c.json(method, path.replace("/v3/", "/r0/"), body)
    return code, out

def set_displayname(c, server, name=BOT):
    uid = urllib.parse.quote(f"@{BOT}:{server}", safe="")
    print("displayname", _mx(c, "PUT", f"/_matrix/client/v3/profile/{uid}/displayname",
                                {"displayname": name})[0], flush=True)

def fresh_room(port, server, name):
    """Unencrypted room, USER+bot joined. Returns (user_client, room_id)."""
    cu, cb = user_client(port, USER), user_client(port, BOT)
    set_displayname(cb, server)
    code, out = _mx(cu, "POST", "/_matrix/client/v3/createRoom",
                        {"name": name, "preset": "private_chat",
                         "invite": [f"@{BOT}:{server}"]})
    print("createRoom", code, out, flush=True)
    room = out["room_id"]
    rid = urllib.parse.quote(room, safe="")
    print("bot join", _mx(cb, "POST", f"/_matrix/client/v3/rooms/{rid}/join", {})[0],
          flush=True)
    return cu, cb, room

def send(c, room, body, extra=None, txn=None):
    content = {"msgtype": "m.text", "body": body}; content.update(extra or {})
    rid = urllib.parse.quote(room, safe="")
    txn = txn or f"parity{int(time.time()*1000)}"
    code, out = _mx(c, "PUT",
        f"/_matrix/client/v3/rooms/{rid}/send/m.room.message/{txn}", content)
    print("send", code, out, flush=True)
    return out.get("event_id") if isinstance(out, dict) else None

def messages(c, room, limit=30):
    rid = urllib.parse.quote(room, safe="")
    code, out = _mx(c, "GET",
        f"/_matrix/client/v3/rooms/{rid}/messages?dir=b&limit={limit}")
    evs = out.get("chunk", []) if isinstance(out, dict) else []
    print("messages", code, [(e.get("event_id"), e.get("content")) for e in evs],
          flush=True)
    return evs

def find_by_body(evs, body, exclude_ids=()):
    return [e for e in evs if e.get("content", {}).get("body") == body
            and e.get("event_id") not in exclude_ids]


def setup_matrix(tag, app_url, room_name):
    """Walk Element/FluffyChat sign-in screen by screen (dumps each).
    Generic setup_server_login labels miss 'I already have an account'
    / homeserver-change flows. Stops when the seeded room is visible;
    raises named gate with UI otherwise."""
    import time as _t
    for step in range(16):
        r = dump(f"{tag}-mx-step{step}")
        r = dismiss_dialogs(r, tag)
        flat = " ".join((x[0] or "") + " " + (x[1] or "") for x in texts(r))
        print("MX", step, texts(r), flush=True)
        if room_name in flat:
            print("mx: room list reached", flush=True)
            return
        edits = [n for n in nodes(r) if "EditText" in n.get("class", "") or "AutoComplete" in n.get("class", "")]
        # homeserver field present (label mentions homeserver/server/url)
        if edits and any(k in flat.lower() for k in
                         ("homeserver", "home server", "server address",
                          "custom server")) \
                and "password" not in flat.lower():
            try:
                if find(r, rid="loginServerUrlFormHomeServerUrl"):
                    set_field_by_rid("loginServerUrlFormHomeServerUrl",
                                     app_url, tag + "-mx-server")
                else:
                    set_field(["homeserver", "server", "url"],
                              ["Homeserver", "Home server", "Server address",
                               "Server", "URL", "Address"], app_url,
                              tag + "-mx-server")
            except Exception as e:
                print("mx server field miss", e, flush=True)
                tap_node(edits[0]); _t.sleep(0.8)
                clear_field(); type_value(app_url)
            hide_kb(); _t.sleep(2)
            r2 = dump(tag + "-mx-server-filled")
            print("MX SERVER FILLED", texts(r2), flush=True)
            radios = [n for n in nodes(r2)
                      if "RadioButton" in n.get("class", "")
                      and app_url in (n.get("content-desc") or "")]
            if radios:
                x, y = center(radios[0])
                adb("shell", "input", "tap", str(x), str(y))
            else:
                try_tap([], ["Continue", "Next", "Connect", "Sign in",
                             "Log in", "Done", "OK"], tag + "-mx-server-next")
            _t.sleep(4); continue
        if edits and "password" in flat.lower():
            if find(r, rid="loginField"):
                # coordinate fill: set_field_by_rid spliced into password
                for node, val in [(find(r, rid="loginField")[0], USER),
                                  (find(r, rid="passwordField")[0], PASS)]:
                    x, y = center(node)
                    adb("shell", "input", "tap", str(x), str(y))
                    _t.sleep(1); clear_field(); type_value(val); _t.sleep(0.5)
                hide_kb(); dump(tag + "-mx-filled")
                tap_rid("loginSubmit", tag + "-mx-submit")
            else:
                try:
                    set_field(["username", "user", "email", "login"],
                              ["Username", "User name", "Email", "User ID",
                               "Matrix ID"], USER, tag + "-mx-user")
                except Exception as e:
                    print("mx user field miss", e, flush=True)
                set_field(["password"], ["Password"], PASS, tag + "-mx-pass")
                hide_kb(); dump(tag + "-mx-filled")
                tap_any(["login", "sign_in"],
                        ["Sign in", "Sign In", "Log in", "Login", "Continue"],
                        tag + "-mx-submit")
            _t.sleep(8); continue
        if find(r, rid="bottom_action_rooms"):
            tap_rid("bottom_action_rooms", tag + "-mx-rooms")
            _t.sleep(4); continue
        acted = False
        for lab in ["I already have an account", "Sign in", "Log in",
                    "Login", "Select a custom homeserver", "Other", "Change homeserver", "Use other homeserver",
                    "Other homeserver", "Custom homeserver", "Edit",
                    "Change", "Continue", "Next", "Get started",
                    "Skip", "Not now", "Use password", "Password"]:
            if exact_nodes(r, lab):
                # 'Edit'/'Change' only when a homeserver is shown
                if lab in ("Edit", "Change") and "matrix.org" not in flat \
                        and "homeserver" not in flat.lower():
                    continue
                print("mx advancing via", lab, flush=True)
                hit = exact_nodes(r, lab)
                if hit:
                    x, y = center(hit[0])
                    adb("shell", "input", "tap", str(x), str(y))
                else:
                    try_tap([], [lab], tag + "-mx-advance")
                _t.sleep(3); acted = True; break
        if acted:
            continue
        if not texts(r):
            _t.sleep(5); continue
        raise RuntimeError(f"matrix setup gate step {step} ui={texts(r)}")
    r = dump(tag + "-mx-timeout")
    if room_name not in " ".join((x[0] or "") for x in texts(r)):
        raise RuntimeError(f"matrix setup gate: room {room_name!r} never "
                           f"visible ui={texts(r)}")
