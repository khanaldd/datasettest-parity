# Seed — nextcloud-16039 (NOT YET RUN)
- Start compose with NC_ADMIN_USER/NC_ADMIN_PASSWORD set to made-up values (env only, never commit). Host http://127.0.0.1:9412; emulator app server URL http://10.0.2.2:9412.
- Wait for install, sign in as admin (env credentials). Verify files_downloadlimit capability present/enabled (occ app:list; enable if needed).
- Create folders Projects/2026/Clients, upload small harbour-brief.pdf via WebDAV.
- Create public link share: label `Harbour client copy`, download limit 5, allow-editing, no expiry, hide-download off (web UI or OCS API).
- Download file twice through public link (count=2, remaining=3). Capture shares API object verbatim; record exact limit/count field names in validation.md (prove gate).
- Reset between runs: delete/recreate share or reset limit+count to limit 5 / count 2 / label `Harbour client copy` / allow-editing / no expiry / hide-download off; verify remaining=3 via API before each run.
- Website run: same seeded share state, same edit task in web Sharing panel.


Batch2 prep: port 12202 (127.0.0.1 host / 10.0.2.2 emulator), supersedes pack draft port. Local prep only, NOT run, NOT PROVEN. Made-up accounts only.
