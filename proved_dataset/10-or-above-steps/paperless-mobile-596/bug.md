# paperless-mobile-596 — editing document date saves previous day (GMT+8)
> Status update (AV5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.

- Report: https://github.com/astubenbord/paperless-mobile/issues/596 (nroach44, 2026-03-26), 214 words verbatim in bug-report.txt
- Reported: app 4.0.1, Paperless-ngx 2.20.13 (body also says 4.20.10/4.20.13, read as 2.20.x), device en_au, Australia/Perth GMT+8, server ISO8601
- Fix: PR #550 'fix: correct date serialization' merged 2026-03-03 (ce2ddc0, closes #490, in v4.3.2 per maintainer comment on #596); PR #599 merged 2026-03-27 (faacb78) closes #596, first release containing it v4.3.3 (2026-03-26/27). Pair uses reported buggy v4.0.1 vs v4.3.3.
- Server: paperlessngx/paperless-ngx:2.20.13 (Docker Hub tag verified 2026-12-22) + postgres:16 + redis:7. Emulator timezone MUST be Australia/Perth (deterministic config, not timing).
- Cleartext: Dart/Dio stack resolved in B4 — no usesCleartextTraffic/networkSecurityConfig in manifest at v4.0.1/v4.3.3 (checked raw), but dart:io sockets do not enforce Android cleartext policy; http://10.0.2.2 expected to work. B23: upstream pubspec (development) lists dio with no cronet_http/native_dio_adapter, and upstream issue #736 describes stack as dio -> dart:io HttpClient; exact-tag v4.0.1/v4.3.3 pubspec still to confirm before proof. HOLD also: PR #599 merge 2026-03-27 vs v4.3.3 dated 2026-03-26/27 containment unverified; server 2.20.13 is a reinterpretation of reported 4.20.13.
- Actions: 14 (medium)

## App steps (first screen after sign-in; seeded doc in saved view 'Harbour invoices')
1. Open saved view / Documents list
2. Tap search field
3. Type 'Harbour crane invoice'
4. Tap the document result
5. Tap Edit
6. Tap title field
7. Retype title 'Harbour crane invoice March'
8. Tap correspondent field
9. Choose correspondent 'Harbour Cranes Ltd'
10. Tap document type field
11. Choose type 'Invoice'
12. Tap created-date field
13. Enter/pick 2026-03-26  <-- BUG STEP: buggy app serialises to previous day in GMT+8
14. Tap Save

## Website steps
Same search/document, Edit, same title/correspondent/type, set created date 2026-03-26, Save. Web stores 2026-03-26 (per report web shows app-saved wrong date, i.e. server value wrong).

## Saved data (API GET /api/documents/{id}/)
- Buggy: created = 2026-03-25
- Fixed: created = 2026-03-26
- Website: created = 2026-03-26

## Neutral goal
"In Paperless, find the document 'Harbour crane invoice' and edit it: set the title to 'Harbour crane invoice March', correspondent to Harbour Cranes Ltd, document type to Invoice, and the created date to 2026-03-26. Save the changes."

## Resolution G6 (2026-12-22, screening only, NOT PROVEN)
- Verdict: **READY (ready-to-prove)**. Words 214, actions 14, port 12403.
- Chronology resolved/corrected: PR #599 'fix: widget rendering errors' merged 2026-03-27T16:57Z (faacb78, closes #596); v4.3.3 published 2026-03-26 and v4.3.4 2026-03-27T07:49Z both PREDATE that merge, so neither contains it. Maintainer on #596 (2026-03-26): 4.3.2 'includes a fix for the one-off date issue'; v4.3.5 published 2026-03-29 is first release after PR #599 and also contains PR #611 'fix: iso-8601 date locale error' — use v4.3.5 as fixed APK (apk-after.txt updated), not v4.3.3 (which warned against use without remote date locale; reporter used ISO8601).
- Cleartext exact tags: pubspec.yaml at v4.0.1 and v4.3.5 both list dio ^5.9.0 + pretty_dio_logger, no cronet_http/native_dio_adapter (raw source read 2026-12-22) => dart:io HttpClient, Android cleartext policy not enforced; http://10.0.2.2:12403 expected, confirm at prove.
- APK pair: explicit app-x86_64-release.apk both sides (4.0.1 105,402,215 B; 4.3.5 105,526,243 B, GitHub digest sha256:0f55be435b828eff23af48b3ff3edbf01e5c8f24839a324c4206974112c65818). Signer/SHA of before verify at approved download; fresh-install each run.
- Server: reported '4.20.13' does not exist as paperless-ngx version; reinterpreted 2.20.13, Docker Hub tag paperlessngx/paperless-ngx:2.20.13 verified exists 2026-12-22 — state as inferred at prove. Aux postgres:16/redis:7 are floating minor tags: pin exact patch/digest at seed and record. Emulator TZ Australia/Perth + en_au deterministic config.
- Cap: Paperless Mobile 1/3. Prove gates: buggy saves created=previous day 3/3, fixed+web save entered date; if buggy 4.0.1 blocks/wrong differently, not proven.
