# Audit verdict — nextcloud-notes-1104

- Verdict: **HOLD** (screening only, NOT PROVEN, nothing run)
- Honest report words: 180 (substantive; 0 = verbatim not retrieved)
- Honest post-sign-in actions: 9 (below-12)
- Assigned host port: 12903 (127.0.0.1 only; emulator http://10.0.2.2:12903)
- Best pack copied from: `parity-new-bugs-staging-A2/nextcloud/nextcloud-notes-1104`
- Reason: strong evidence recount9; x86_64 inferred; server app unpinned

## O1 resolution 2026-12-22 — READY-B (screening only, NOT PROVEN)
- Cleartext exact-tag both: network_security_config cleartextTrafficPermitted=true at v3.2.2 and v3.4.1, manifest references it.
- x86_64: single archive APK per version; app/build.gradle at both tags has no abiFilters/splits/NDK restriction (universal). Native libs/signer at download gate.
- 9 actions tier B; cap 1/3 ready-track (818/2732 REJECT, COUNTS Notes3/3 stale — parent recount).
- Verdict: **READY-B**. See ../RESOLUTION-O1.md.
