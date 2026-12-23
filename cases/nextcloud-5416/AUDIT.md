# Audit verdict — nextcloud-5416 (R1 merge 2026-12-22)
- Verdict: **READY-B** (ready-to-prove tier B, screening only, NOT PROVEN, nothing downloaded/run)
- Words: 122 verbatim incl. server-log lines (body recount matches pack)
- Actions: 5-6 honest post-sign-in (tier B labelled, no padding to 12)
- Port: 12905 (127.0.0.1 only; emulator http://10.0.2.2:12905), renumbered from staging 9571
- Gates PASS (pack files): fix PR #5614 "Fix #5416" UTF8 PostMethod; wrong saved filename gr??e.* evidenced in reporter server log (file created despite visible error dialog — wrong data, not clean block); cleartext exact both tags; x86_64 F-Droid archive both, official sizes stated; Docker nextcloud:18.0.4-apache + postgres:12 (aux pin at seed).
- Prove gates: first-fixed 3.11.0 is chronological inference — confirm PR #5614 inclusion or move to first containing release; website-oracle create route not explicitly reporter-tested (confirm web creates grüße.* on same server); template-create route on stock NC18 (or same-PostMethod fallback); signer/SHA.
- Cap: fills NC Files 3/3 (16039 + 7925 + 5416); nextcloud-6412 therefore cap-blocked.
- Source pack: parity-new-bugs-staging-P-github/slice4/packs/nextcloud-5416
