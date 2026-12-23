"""Matrix/Synapse helpers for batch8 (LOCAL PREP ONLY, not run, NOT PROVEN).
Made-up accounts only; access tokens in memory, never printed."""
import time, urllib.parse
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

def set_displayname(c, server, name=BOT):
    uid = urllib.parse.quote(f"@{BOT}:{server}", safe="")
    print("displayname", c.json("PUT", f"/_matrix/client/v3/profile/{uid}/displayname",
                                {"displayname": name})[0], flush=True)

def fresh_room(port, server, name):
    """Unencrypted room, USER+bot joined. Returns (user_client, room_id)."""
    cu, cb = user_client(port, USER), user_client(port, BOT)
    set_displayname(cb, server)
    code, out = cu.json("POST", "/_matrix/client/v3/createRoom",
                        {"name": name, "preset": "private_chat",
                         "invite": [f"@{BOT}:{server}"]})
    print("createRoom", code, out, flush=True)
    room = out["room_id"]
    rid = urllib.parse.quote(room, safe="")
    print("bot join", cb.json("POST", f"/_matrix/client/v3/rooms/{rid}/join", {})[0],
          flush=True)
    return cu, cb, room

def send(c, room, body, extra=None, txn=None):
    content = {"msgtype": "m.text", "body": body}; content.update(extra or {})
    rid = urllib.parse.quote(room, safe="")
    txn = txn or f"parity{int(time.time()*1000)}"
    code, out = c.json("PUT",
        f"/_matrix/client/v3/rooms/{rid}/send/m.room.message/{txn}", content)
    print("send", code, out, flush=True)
    return out.get("event_id") if isinstance(out, dict) else None

def messages(c, room, limit=30):
    rid = urllib.parse.quote(room, safe="")
    code, out = c.json("GET",
        f"/_matrix/client/v3/rooms/{rid}/messages?dir=b&limit={limit}")
    evs = out.get("chunk", []) if isinstance(out, dict) else []
    print("messages", code, [(e.get("event_id"), e.get("content")) for e in evs],
          flush=True)
    return evs

def find_by_body(evs, body, exclude_ids=()):
    return [e for e in evs if e.get("content", {}).get("body") == body
            and e.get("event_id") not in exclude_ids]
