# Seed (draft, not run)
Made-up WebUI account: docker/config/qBittorrent.conf (bind-mounted to /config) seeds admin/<harness made-up default> PBKDF2 hash, so no 4.6.7 random temporary password is generated; harness fallback parses the temp password from `docker logs parity-qbit254` (exact 'provided for this session: <pw>' line) and normalizes via setPreferences to QBIT_USER/QBIT_PASS. Explore-51275926036 failure was regex capturing 'is' + 90 retry hammering; candidates now tried once each, temp first.
Enable RSS processing + RSS auto-downloading in preferences. Seed one RSS feed with a local fixture URL and category parity-cat via API/WebUI before app runs (setup, not counted).
App server URL http://10.0.2.2:12200.
Verify at seed: exact API key torrentContentLayout vs torrentParams.content_layout in GET /api/v2/rss/rules on 4.6.7; new-rule Enabled default unchecked; feed checkbox list populated without feed fetch egress.


Batch2 prep: port 12200 (127.0.0.1 host / 10.0.2.2 emulator), supersedes pack draft port. Local prep only, NOT run, NOT PROVEN. Made-up accounts only.
