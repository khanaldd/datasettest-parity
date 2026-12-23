# Seed — pinkt-335 (NOT YET RUN)
- Start compose with LINKDING_PASSWORD set to a made-up password (env only, never commit).
- Server: http://127.0.0.1:9401 on host; emulator app server URL http://10.0.2.2:9401.
- Account: superuser `parity` created by LD_SUPERUSER_NAME/PASSWORD on first start.
- In linkding web UI: Settings > Integrations, copy the REST API token for Pinkt login and for check.json (token stays in env/notes outside repo files).
- No pre-seeded bookmark: the journey creates it in-app (unread=true), then removes read-later. Reset between runs by deleting the bookmark via API/UI or wiping ./data and restarting.
- Website run: same account, same bookmark fields, remove read-later in web UI.
- Verify at prove time: Pinkt login accepts http://10.0.2.2:9401 + token; autofill does not overwrite typed title/description (disable autofill if needed and record).

## Batch-misc override (local prep, NOT run)
- Host port 12130 (supersedes pack port above); emulator server URL http://10.0.2.2:12130.
- Compose: cases/pinkt-335/docker/compose.yml (single service, digest-pinned).
- Harness: harness/prove_*.py + harness/website_*.py, explore mode first.
