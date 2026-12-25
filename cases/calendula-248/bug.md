# Calendula #248 — HOLD (not proven)

- Issue: Codeberg jlmakiola/calendula #248 (verbatim user text NOT retrieved); changelog https://gitea.jeanlucmakiola.de/makiolaj/calendula/raw/commit/b3fe98907e68eceb03ab295f31efdb887a4429e7/CHANGELOG.md
- App: Calendula, Android calendar provider + DAVx5 sync chain (named extra app). Fixed 2.19.4 (2026-09-01); immediate predecessor version UNVERIFIED.
- Report length: changelog-only, below criteria — flagged HOLD.
- Cap: Calendula 0/3 -> 1/3 if retained.
- Actions: 15 honest app actions.

## Blockers (named, not closed)
1. Verbatim user report #248 not retrieved; only maintainer changelog verbatim below.
2. APK pair: predecessor version, exact assets/sizes/signer, x86_64/universal all UNVERIFIED.
3. Cleartext chain: Calendula writes via Android provider; DAVx5 syncs. DAVx5 network_security_config base-config cleartextTrafficPermitted=true verified in jtx-1815 pack at v4.4.3.2-ose; pin contemporary DAVx5-ose at proof. Server-save attribution (provider EXDATE -> DAVx5 -> CalDAV) unverified.
4. Website equivalence unverified: Nextcloud Calendar web delete-one-occurrence then re-time series must preserve shifted EXDATE; verify in web UI/source.
5. Docker exact: library/nextcloud:35.0.4-apache + Calendar app version to install/record at seed; not run. Note changelog says device's own calendars affected — synced-calendar repro must be confirmed, else REJECT.

## Neutral goal
Delete one occurrence of a weekly repeating event, then change the whole series time, keeping that occurrence deleted on the server.

## App steps (bug step marked where known)
1. (Setup) Configure DAVx5 CalDAV account http://10.0.2.2:9427, sync calendar.
2. Open Calendula, confirm synced calendar visible.
3. Open seeded weekly repeating event.
4. Open the occurrence to delete.
5. Delete this occurrence only.
6. Confirm deletion.
7. Sync via DAVx5.
8. Reopen series.
9. Edit whole series.
10. Change start/end time by one hour.
11. Save series.
12. Sync via DAVx5.
13. Navigate to deleted occurrence date, confirm absent.
14. Open next occurrence, read time.
15. Query CalDAV VEVENT EXDATE (check.json).

## Website steps
Nextcloud Calendar web: delete one occurrence, edit series time, save, read VEVENT EXDATE via CalDAV. Equivalence UNVERIFIED.

## Saved-data expectation
Right: EXDATE travels/shifts with re-timed series; deleted occurrence stays deleted server-side.
Wrong (buggy): Buggy: EXDATE not carried across re-time; deleted occurrence reappears in server VEVENT.

Status: NOT YET RUN

## Resolution G5 (2026-12-22, screening only, nothing run/downloaded)
- Verbatim: NOT retrieved. Codeberg fetch 2026-12-22 HTTP 429 after 60s spaced wait; search returned changelog/commit only. Words=0.
- Local-only scope: NOT local-only on current evidence. Fix commit 'Move EXDATE with the series when its times change (#248) (#249)'; 2.19.4 notes also mention EXDATE zone prefixes 'the provider and DAVx5 actually write', i.e. synced-calendar path. Changelog 'device's own calendars are affected' reads as also-affected, not exclusively local. Synced repro still must be confirmed at proof (provider EXDATE -> DAVx5 -> CalDAV), else REJECT then.
- Fix/APK: predecessor resolved: 2.19.3 (2026-08-22 changelog; F-Droid archive 2.19.3 2026-08-26) -> 2.19.4 (2026-09-01; archive 2026-09-05). F-Droid recent versions list arm64/armeabi/x86/x86_64, developer-signed; exact 2.19.3/2.19.4 size/signer/x86_64 still UNVERIFIED.
- Cleartext: Calendula no network; DAVx5 chain, base-config cleartext true at v4.4.3.2-ose (prior pack); pin contemporary DAVx5-ose + re-verify.
- Website: Nextcloud Calendar web delete-one-occurrence + re-time series preserving shifted EXDATE UNVERIFIED (manual covers recurring options, not exception scope).
- Docker: library/nextcloud:35.0.4-apache port 9427; Calendar app version record at seed. Not run.
- Recount: 10 (delete occurrence 4 + re-time series 4 + navigation/save). Below 12.
- Verdict: HOLD (verbatim + website + synced-proof gate).

## Resolution F4 (2026-12-22, screening only, nothing run/downloaded)
- Verbatim Codeberg retry: NOT attempted F4: stopped after 429 on agendula-160. bug-report.txt unchanged, words=0 substantive (maintainer changelog only, NOT user report).
- Recount genuine actions: 10 honest core (G5 recount, unchanged; no verbatim to expand journey) — below >=12, so NO upgrade even if verbatim later retrieved without a genuinely longer journey.
- Fix/APK/cleartext/website: unchanged from G5 (see above); exact APK size/signer/x86_64 and cleartext source still UNVERIFIED, no download.
- Local-only check: NOT exclusively local per G5 (EXDATE/DAVx5 synced path; device calendars also affected); synced repro + NC Calendar web re-time equivalence still UNVERIFIED.
- Verdict: HOLD (unchanged).
