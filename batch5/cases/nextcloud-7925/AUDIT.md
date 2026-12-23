# Audit verdict — nextcloud-7925 (R1 merge 2026-12-22)
- Verdict: **READY-A** (ready-to-prove, screening only, NOT PROVEN, nothing downloaded/run)
- Words: 263 verbatim user report (bug-report.txt body recount matches pack)
- Actions: 12 honest post-sign-in (create A 4 + open A 1 + create B 4 + share icon/type email/tap option 3; no sign-in/seed/verification padding). Floor risk: if 3.15.0 share UI merges last steps, device recount could drop to ~10 = relabel tier B.
- Port: 12502 (127.0.0.1 only; emulator http://10.0.2.2:12502), renumbered from staging 9570
- Gates PASS (pack files): fix PR #7992 explicit "Fix #7925", first-fixed 3.15.1 (release notes "share fix"); wrong server data claimed share record path /A vs /A/B via OCS readback; website correct per reporter; cleartext exact both tags (manifest + network_security_config); x86_64 in F-Droid archive listing both, official GitHub APK sizes stated; Docker nextcloud:20.0.6-apache + postgres:13 (aux patch/digest pin at seed).
- Prove gates: share-record path vs email-text-only (downgrade if path is /A/B), signer/SHA same channel, device recount >=12, mail/second-user seed with no real mail.
- Cap: NC Files ready 16039 + 7925 + 5416 = 3/3 incl. existing-dataset accounting in COUNTS (NC Files was 1/3); no further NC Files promotion without displacement.
- Source pack: parity-new-bugs-staging-P-github/slice4/packs/nextcloud-7925
