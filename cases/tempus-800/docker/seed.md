# Seed (draft, NOT YET RUN)
1. Generate 4 short tagged audio files in docker/music: album "Parity Album", artist "Parity Artist", titles Parity Track 1..4 (e.g. ffmpeg sine tones with ID3 tags). No copyrighted media.
2. Start compose, create first admin via Navidrome web UI with a made-up account (password from env, never commit), wait for scan to index 4 tracks.
3. No seeded playlist (B23: app/website creates it, report step 0). Record getPlaylists before-state (no Parity Edit 800); reset server data between before/after/website runs so each starts identical; record playlist id + getPlaylist read-back after.


Batch2 prep: port 12201 (127.0.0.1 host / 10.0.2.2 emulator), supersedes pack draft port. Local prep only, NOT run, NOT PROVEN. Made-up accounts only.
