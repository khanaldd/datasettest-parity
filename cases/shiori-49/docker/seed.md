# Seed (NOT YET RUN)
- Made-up account only. v1.7.2 seed route (explore-51275882058: POST /api/v1/accounts=404, JWT in X-Session-Id=500 session expired): login first-run owner shiori/gopher via POST /api/v1/auth/login, take legacy session id from message.session, create parity via legacy POST /api/accounts with X-Session-Id=<session> (Bearer/PUT/v1 fallbacks in harness), then login as parity. No register route / account CLI in v1.7.2; web-register not needed.
- App settings "Create archive" ON in both arms before journey (setup, not counted).
- Server "Create archive by default" OFF initially (isolate app field); website arm requests archive explicitly. If web UI at v1.7.2 cannot, mirror reporter setup (server default ON all arms) and re-verify buggy hasArchive=false. See bug.md gate 4.
- Egress to https://example.com/ required for archive creation; poll GET /api/bookmarks identical window both arms.
- Verify ghcr.io/go-shiori/shiori:v1.7.2 image exists before any pull (approval needed).

## Batch-misc override (local prep, NOT run)
- Host port 12131 (supersedes pack port above); emulator server URL http://10.0.2.2:12131.
- Compose: cases/shiori-49/docker/compose.yml (single service, digest-pinned).
- Harness: harness/prove_*.py + harness/website_*.py, explore mode first.
