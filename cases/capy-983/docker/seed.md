# Seed — capy-983 (NOT YET RUN)
- Host http://127.0.0.1:9414; emulator http://10.0.2.2:9414. Made-up account only; real credentials via env at prove time, compose passwords are env-only (${ADMIN_PASSWORD}/${POSTGRES_PASSWORD}), never commit values.
- Miniflux: create category Parity, subscribe http://feed-fixture/parity.xml (compose network), refresh; 4 unread entries Parity A-D with fixed pubDates making swipe order unambiguous.
- Capy account type: Reader API (Google Reader) pointing at Miniflux base URL, seed username/password.
- Reset = wipe volumes + fresh APK install; entries must start all unread each run.
- Website run: same category/feed, open A,B,C,B,C,D in order, back, refresh; all read.
- Fixture determinism: parity.xml exactly 4 items, GUIDs parity-a/b/c/d, titles Parity A-D, pubDates 2025-03-01..04 spaced 1 day assigned so displayed order A-B-C-D (calibrate/flip before buggy runs, record final), no images/external links, manual refresh only, wipe db volumes each run.
