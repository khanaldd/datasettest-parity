> AV5: NOT-YET-RUN — READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); any HOLD/promotion wording below is stale pack history. Nothing downloaded/run.

# Validation / prove gates — deck-204 (HOLD)

Screening only. Nothing run or downloaded. To promote to READY-B, evidence each:
1. Fix linkage: identify the 2019-12-06 referencing commit and confirm it is in 0.0.15 (tag/changelog), and that 0.0.14 (2019-11-09) still has the bug.
2. APK pair: official F-Droid archive 0.0.12 + 0.0.15 installable on x86_64 emulator (ABI check after Samarg approves download listing).
3. Cleartext: both Deck builds + the Nextcloud Files SSO app build accept http://10.0.2.2:12904 (manifest/network-security config or live sign-in at prove time).
4. Server: exact pinned Nextcloud Docker tag (17-era) + Deck server app version (>=0.6.4) installable reproducibly; record tags/digests.
5. Website-correct: Deck web UI move preserves due datetime on the same server version.
6. Determinism: emulator TZ=UTC; repeat buggy move twice; API readback duedate time 00:00 buggy vs 14:30 fixed/website.
7. Cap: Deck would become ready 3/3 — confirm cap counting (ready-only vs all packs) with parent before promotion.
