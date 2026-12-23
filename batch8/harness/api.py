"""Tiny HTTP helper for batch4 seed/check (LOCAL PREP ONLY, not run).
Prints status+truncated body for every call (explore-first evidence);
never prints Authorization values. Made-up accounts only."""
import json, time, urllib.request, urllib.parse, urllib.error, http.cookiejar

class Client:
    def __init__(self, base):
        self.base = base.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar))
        self.headers = {}

    def req(self, method, path, body=None, headers=None, raw=False, form=False):
        data, ctype = None, None
        if isinstance(body, bytes):
            data = body
        elif isinstance(body, dict) and form:
            data = urllib.parse.urlencode(body).encode()
            ctype = "application/x-www-form-urlencoded"
        elif body is not None:
            data = json.dumps(body).encode(); ctype = "application/json"
        h = dict(self.headers); h.update(headers or {})
        if ctype: h.setdefault("Content-Type", ctype)
        # 51291982099/51291967080: unquoted space in query (SearchTerm=
        # Parity Movie) -> urllib "URL can't contain control characters",
        # item lookup silently returned [] and seed gate fired.
        path = path.replace(" ", "%20")
        r = urllib.request.Request(self.base + path, method=method, data=data, headers=h)
        try:
            with self.opener.open(r, timeout=30) as resp:
                b, code = resp.read(), resp.status
        except urllib.error.HTTPError as e:
            b, code = e.read(), e.code
        except Exception as e:
            print("http", method, path, "ERR", e, flush=True); return 0, b"" if raw else ""
        out = b if raw else b.decode("utf-8", "ignore")
        print("http", method, path, code,
              (out[:900] if isinstance(out, str) else f"<{len(out)} bytes>"), flush=True)
        return code, out

    def json(self, method, path, body=None, headers=None, form=False):
        code, txt = self.req(method, path, body, headers, form=form)
        try: return code, json.loads(txt)
        except Exception: return code, txt

def wait_health(client, path="/", timeout=300, want=(200, 302, 401, 403)):
    t0 = time.time()
    while time.time() - t0 < timeout:
        code, _ = client.req("GET", path)
        if code in want: return code
        time.sleep(5)
    raise RuntimeError(f"server not healthy at {path} in {timeout}s (explore/docker logs)")
