# Seed (draft, NOT YET RUN)
1. Generate 4 short tagged audio files in docker/music: album "Parity Album", artist "Parity Artist", titles Parity Track 1..4 (e.g. ffmpeg sine tones with ID3 tags). No copyrighted media.
2. Start compose, create first admin via Navidrome web UI with a made-up account (password from env, never commit), wait for scan to index 4 tracks.
3. Create seeded playlist via web UI: "Parity Public 969", public checkbox ON, containing Parity Track 1 only.
4. Record playlist id + getPlaylist read-back before app run; reset server data between before/after/website runs so each starts identical.


Batch2 prep: port 12203 (127.0.0.1 host / 10.0.2.2 emulator), supersedes pack draft port. Local prep only, NOT run, NOT PROVEN. Made-up accounts only.
