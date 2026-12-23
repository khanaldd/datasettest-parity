# capy-983 — Capy Reader re-viewed articles toggled back to unread on Miniflux (Reader API)
- Issue: https://github.com/jocmp/capyreader/issues/983 opened 2025-03-21, reported on main build 2025.03.117 (commit c45db652); reporter confirmed Reader API account pointing to Miniflux.
- Fix: PR #985 "Don't send edit-tag if unchanged" merged 2025-03-22, first fixed release 2025.03.1118 (2025-03-22) release notes list PR #985; maintainer reproduced on Miniflux, reporter confirmed gone after fix.
- Mechanism: Miniflux Google Reader API edit-tag toggles state; buggy app re-sent edit-tag for already-read B/C on re-view, toggling them unread on server. Fixed app only sends edit-tag when local state changed.
- Before: 2025.03.1117 (2025-03-19, immediately before fix; contains reported main behaviour). After: 2025.03.1118 first fixed.
- Server: Miniflux 2.2.6 inferred contemporary (Docker tag miniflux/miniflux:2.2.6 verified exists, pushed 2025-02-23; 2.2.7 came 2025-04-02, after report). Needs Postgres (compose draft).
- Report words: 210 verbatim. Action count: 14 (medium; drawer/category/filter navigation + reporter swipe sequence + refresh; labels to verify on device).
- Cleartext http://10.0.2.2: VERIFIED source both tags — capy/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true", referenced from capy AndroidManifest.
- x86_64: single official app-free-release.apk asset each release, no ABI split seen; verify native libs/ABI at download.
- Cap: no Capy case packed in B2/B9 (1313/1419 etc HOLD/REJECT); 1 of max 3. ReadYou cap unaffected (1207 packed stands, not recounted).
- NOT reproduced. Screening only.

## App steps
1. Open navigation drawer
2. Tap Parity category/group
3. Tap Parity feed
4. Tap Unread filter/tab
5. Tap article A (oldest of A-D as listed; record actual order, use reporter order)
6. Swipe left to B
7. Swipe left to C
8. Swipe right back to B (re-view)
9. Swipe left to C (re-view)
10. Swipe left to D
11. Tap back to feed list
12. Pull down to refresh/sync  <-- BUG STEP (B and C return to unread on server; A and D stay read)
13. Tap Unread filter again to confirm B/C listed (observation, counted as navigation)
14. Tap back / drawer to leave feed (end state)

## Website steps (same task, roughly same order)
1. Miniflux web: open Parity category, open Parity feed, Unread view
2. Open A, then B, then C, back to B, then C, then D (web entry navigation / open each in same order)
3. Return to feed list and refresh
4. All of A-D remain read

## Saved data
Buggy: B and C status=unread on Miniflux server after refresh; A and D status=read. Correct: A-D all status=read.
Check: Miniflux API GET /v1/entries?status=unread (or /v1/feeds/{id}/entries) with seed API key from env, filter titles Parity A-D; also web UI unread list.

## Neutral goal (no failure hint)
In Capy Reader open the Parity feed's unread articles, read A, swipe through B and C, swipe back to B, forward through C to D, go back to the list, and refresh.

## Risks at prove time
- Article order: feed fixture pubDates must make A-D order unambiguous in app list and swipe order; record actual order first run, do not change goal if order differs — rename seed titles to match displayed order before buggy runs.
- Swipe direction/labels in 2025.03.1117 to verify on device; reporter sequence is the contract.
- Reader API auth: Miniflux Google Reader API needs username/password (not API key) for Capy; seed account made-up only, credentials via env.
- If drawer/category/filter steps collapse (feed already open), recount honestly; core reporter sequence is 9 actions, navigation must genuinely occur or return to HOLD (no padding).
- Miniflux private-network feed fetch: feed-fixture on compose network; if Miniflux blocks private feed URL in 2.2.6, seed entries via API/DB instead and record.

## Resolution 2026-12-22 (screening, NOT YET RUN) — READY (prove-gates below)
- Fix VERIFIED: 2025.03.1118 release notes list PR #985 "Don't send edit-tag if unchanged" https://github.com/jocmp/capyreader/releases/tag/2025.03.1118 ; before 2025.03.1117 single official app-free-release.apk (pack sizes from release metadata).
- APK/x86_64: gradle 2025.03.1118 versionCode 1118, applicationId com.capyreader.app, no ABI splits (universal) https://raw.githubusercontent.com/jocmp/capyreader/2025.03.1118/app/build.gradle.kts ; F-Droid archive lists 2025.03.1117 (2025-03-23) and 2025.03.1118 (2025-03-26), newest ABIs incl x86_64 https://apt.izzysoft.de/fdroid/index/apk/com.capyreader.app?repo=archive . 1117 versionCode inferred 1117 by suffix pattern, verify at download. Signer not stated online: fresh installs only, verify signer match+x86_64 at download-list stage.
- Cleartext: pack source-verified both tags network_security_config cleartextTrafficPermitted=true (credited); re-confirm in downloaded APKs as gate.
- Recount honest: exactly 12 post-sign-in (drawer, category, feed, Unread, tap A, swipe B, C, back-to-B, C, D, back, refresh). Draft steps 13-14 were observation/leave padding — removed from count. GATE: if drawer/category/filter navigation collapses because feed opens directly, recount <12 and downgrade HOLD; do not pad.
- Aux images pinned in compose draft: postgres:16.4-alpine and nginx:1.27.3-alpine (both tags evidenced in Docker pinning table https://dev.to/oriancy/we-audited-12-default-docker-mcp-image-pins-for-2025-2026-cves-n8n-cvss-100-nginx-mcp-30nd ); Miniflux miniflux/miniflux:2.2.6 already exact. Verify all tags pullable at download-list stage, record digests then.
- Feed fixture determinism (seed.md updated): exactly 4 entries Parity A-D, fixed GUIDs, pubDates spaced 1 day, no other entries, manual refresh only, wipe volumes between runs so all start unread. Calibrate displayed/swipe order on first seed (before buggy runs): if order is D-C-B-A, flip pubDate assignment so displayed order is A-B-C-D; record final fixture. GATE: Miniflux 2.2.6 must fetch http://feed-fixture/parity.xml on compose network; if private-network fetch blocked, HOLD (do not invent API entry creation).
- Website: Miniflux web same order A,B,C,B,C,D + refresh, all read (gate). API check /v1/entries?status=unread B,C wrong. Cap 1/3. NOT PROVEN.
