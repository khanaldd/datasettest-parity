# komelia-105 M4 audit

Verdict HOLD-B. Not in merged pool at M4 check. No https/PR waiver. Blockers:
- first fixed release unproven
- exact-tag cleartext unverified
- x86_64 native libs unverified
- action recount borderline: return-home must count as task step or count falls to 5 (<Tier B floor 6)
- exit-sync determinism 3/3 unproven

Screening only, NOT PROVEN.

# Audit verdict — komelia-105 (M merge 2026-12-22, screening only, NOT PROVEN, nothing run/downloaded)

- Verdict: **HOLD-B**
- Honest report words: ~155 (short-clear precedent vicu-99 34w READY-A; not rejected solely for short)
- Honest post-sign-in actions: 6
- Assigned host port: 9548 (127.0.0.1 only; emulator http://10.0.2.2:9548)
- Best pack copied from: `parity-new-bugs-staging-M4/komelia-105`
- Reason: verbatim uncaptured; first-fixed unproven (0.18.1 may contain fix), exact cleartext/x86_64 unverified, recount borderline 5-6

## O1 resolution 2026-12-22 — READY-B (screening only, NOT PROVEN)
- First-fixed proven: 0.18.1 published 2026-01-11 + reported buggy 2026-01-13; fix commit 0e6639cf 2026-01-13 closes #105; 0.18.2 published 2026-01-17 changelog names first-page-on-switch fix.
- Cleartext exact both tags: identical manifest blob c7c3331f usesCleartextTraffic=true + nsc cleartextTrafficPermitted=true.
- Route corrected to switch-to-next-book (direct open does not discriminate); 7 actions tier B, book1 seeded 2 pages.
- Docker gotson/komga:1.23.6 tag unverified (Docker Hub 429 hard stop O1); verify at seed.
- Verdict: **READY-B**. See ../RESOLUTION-O1.md.
