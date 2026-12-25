# Audit verdict — nextcloud-notes-935 (R-merge2 2026-12-22, staging-R2 sliceA)
- Verdict: **HOLD** (tier A claimed, floor B; screening only, NOT PROVEN) — claimed HOLD confirmed.
- Words: ~260 substantive verbatim. Actions: floor ~10, ceiling 12+ (title-dialog taps uncertain; do not claim A).
- Port: 9570 (127.0.0.1 only; emulator http://10.0.2.2:9570), renumbered from staging 9582. Compose is draft-only, server UNPINNED — do not run.
- Gates PASS: verbatim report; wrong server data (manual title "Foo Bar" overwritten by first line on save); website correct explicit per reporter; deterministic per report.
- HOLD gates: no linked fix found (closed 2021-01-10, first-fixed unknown, comments not retrieved — GitHub core API 403 stopped); buggy version/server unstated (pair + Docker pin cannot be pinned without inference); cleartext/SSO/x86_64 pair unverified.
- Cap: Notes ready 1104+1205 = 2/3; this HOLD tracked fills 3/3 — promotion would need cap slot, no further Notes case without displacement.
