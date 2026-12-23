#!/usr/bin/env python3
"""Shared Navidrome seed/check for tempus-800/969 (LOCAL PREP ONLY).
Fixture: 4 short tagged tracks generated into the case docker/music bind
mount (ffmpeg sine MP3 if present, else WAV named by title), scan triggered
via Subsonic startScan, admin created via Navidrome auth endpoints
(createAdmin variants tried + printed; token never printed).
Check via Subsonic getPlaylists/getPlaylist (public + entry titles)."""
import os, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import USER, PASS

TRACKS = [f"Parity Track {i}" for i in range(1, 5)]

class Navidrome:
    def __init__(self, port, case):
        self.port, self.case = port, case
        self.base = f"http://127.0.0.1:{port}"
        self.app_url = f"http://10.0.2.2:{port}"
        self.token = None
        self.song_ids = {}

    def _req(self, method, path, body=None, headers=None):
        req = urllib.request.Request(self.base + path, method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                raw = r.read().decode("utf-8", "ignore")
                return r.status, dict(r.headers), (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "ignore")
            try: return e.code, dict(e.headers), json.loads(raw)
            except Exception: return e.code, dict(e.headers), raw[:500]

    def subsonic(self, endpoint, **params):
        q = urllib.parse.urlencode({"u": USER, "p": PASS, "v": "1.16.1",
                                    "c": "parity", "f": "json", **params})
        with urllib.request.urlopen(f"{self.base}/rest/{endpoint}?{q}", timeout=25) as r:
            d = json.loads(r.read().decode())
        resp = d.get("subsonic-response", {})
        print("subsonic", endpoint, resp.get("status"),
              json.dumps(resp)[:1200], flush=True)
        return resp

    def ensure_admin(self):
        for i in range(30):
            code, hdrs, d = self._req("POST", "/auth/login",
                                      {"username": USER, "password": PASS})
            print("navidrome login try", code,
                  list(d) if isinstance(d, dict) else str(d)[:200], flush=True)
            if code == 200:
                self.token = (d.get("token") if isinstance(d, dict) else None) or \
                    hdrs.get("X-ND-Authorization") or hdrs.get("x-nd-authorization")
                return
            for path in ["/auth/createAdmin", "/api/auth/createAdmin"]:
                code, _, d = self._req("POST", path,
                    {"username": USER, "password": PASS, "name": "Parity"})
                print("createAdmin try", path, code, str(d)[:300], flush=True)
                if code in (200, 201):
                    break
            time.sleep(2)
        raise RuntimeError("navidrome admin seed failed (see createAdmin tries)")

    def music_dir(self):
        here = os.path.dirname(os.path.abspath(__file__))
        d = os.path.join(here, "..", "cases", self.case, "docker", "music")
        os.makedirs(d, exist_ok=True)
        return d

    def generate_tracks(self):
        d = self.music_dir()
        for i, title in enumerate(TRACKS, 1):
            mp3 = os.path.join(d, f"{title}.mp3")
            if os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
                continue
            r = subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
                "-i", f"sine=frequency={440 + i * 40}:duration=3",
                "-metadata", f"title={title}", "-metadata", "artist=Parity Artist",
                "-metadata", "album=Parity Album", "-metadata", f"track={i}",
                mp3], capture_output=True, text=True)
            print("ffmpeg", title, r.returncode, (r.stderr or "")[-300:], flush=True)
            if r.returncode != 0 or not os.path.exists(mp3):
                # WAV fallback: title from filename; Navidrome indexes it.
                import wave, struct, math
                wav = os.path.join(d, f"{title}.wav")
                with wave.open(wav, "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
                    frames = b"".join(struct.pack("<h", int(6000 * math.sin(
                        2 * math.pi * (440 + i * 40) * t / 8000))) for t in range(8000 * 3))
                    w.writeframes(frames)
                print("wav fallback", wav, flush=True)

    def wait_tracks(self, timeout=180):
        self.generate_tracks()
        try: self.subsonic("startScan.view")
        except Exception as e: print("startScan fail", e, flush=True)
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                resp = self.subsonic("search3.view", query="Parity Track", songCount=20)
                songs = ((resp.get("searchResult3") or {}).get("song") or [])
                self.song_ids = {s.get("title"): s.get("id") for s in songs}
                print("songs found", self.song_ids, flush=True)
                if all(t in self.song_ids for t in TRACKS):
                    return self.song_ids
            except Exception as e:
                print("search wait", e, flush=True)
            try: self.subsonic("startScan.view")
            except Exception: pass
            time.sleep(5)
        raise RuntimeError(f"navidrome tracks not indexed: {self.song_ids}")

    def playlists(self):
        resp = self.subsonic("getPlaylists.view")
        pls = ((resp.get("playlists") or {}).get("playlist") or [])
        if isinstance(pls, dict): pls = [pls]
        print("playlists", [(p.get("id"), p.get("name"), p.get("public")) for p in pls], flush=True)
        return pls

    def playlist_detail(self, pid):
        resp = self.subsonic("getPlaylist.view", id=pid)
        pl = resp.get("playlist") or {}
        entries = pl.get("entry") or []
        if isinstance(entries, dict): entries = [entries]
        print("playlist detail", {k: pl.get(k) for k in ("id", "name", "public", "songCount")},
              [e.get("title") for e in entries], flush=True)
        return pl, [e.get("title") for e in entries]

    def find_playlist(self, names):
        for p in self.playlists():
            if p.get("name") in names:
                return p
        return None

    def delete_playlists(self, names):
        for p in self.playlists():
            if p.get("name") in names:
                print("deletePlaylist", p.get("name"),
                      self.subsonic("deletePlaylist.view", id=p.get("id")).get("status"),
                      flush=True)

    def create_playlist(self, name, titles, public=None):
        ids = [self.song_ids[t] for t in titles]
        resp = self.subsonic("createPlaylist.view", name=name, songId=ids)
        pl = resp.get("playlist") or {}
        pid = pl.get("id")
        if not pid:
            found = self.find_playlist([name])
            pid = found.get("id") if found else None
        print("created playlist", name, pid, flush=True)
        if public is not None and pid:
            self.set_public(pid, public, name)
        return pid

    def set_public(self, pid, public, name=None):
        """Navidrome native API; Subsonic has no public flag. Variants printed."""
        hdrs = {"X-ND-Authorization": f"Bearer {self.token}"} if self.token else {}
        for method, path, body in [
                ("PUT", f"/api/playlist/{pid}", {"id": pid, "name": name, "public": public}),
                ("PATCH", f"/api/playlist/{pid}", {"public": public}),
                ("PUT", f"/api/playlists/{pid}", {"id": pid, "name": name, "public": public})]:
            code, _, d = self._req(method, path, body, hdrs)
            print("set_public try", method, path, code, str(d)[:300], flush=True)
            if code in (200, 201, 204):
                return True
        print("WARNING set_public failed; explore must lock native API shape", flush=True)
        return False

    def seed_base(self):
        self.ensure_admin()
        self.wait_tracks()
