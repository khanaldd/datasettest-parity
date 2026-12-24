# nextcloud-deck-1887 — Editing a colored card clears its color

Status: READY-TO-PROVE (screening only, NOT RUN; no APK downloaded, no Docker/emulator started).
Conditional only on the standard download-list checks: exact F-Droid archive APKs for
1.24.8 / 1.25.3 install on x86_64 with matching signer, plus the required Nextcloud
Files companion APK (see apk-before.txt / apk-after.txt).

## Identity
- App: Nextcloud Deck Android (it.niedermann.nextcloud.deck on F-Droid;
  report used it.niedermann.nextcloud.deck.play from Google Play)
- Server/website: Nextcloud 34.0.1 + Deck server app 1.18.2 (both reported)
- Issue: https://github.com/stefan-niedermann/nextcloud-deck/issues/1887
  (2026-07-03, closed 2026-07-05)
- Report: 361 words body (verbatim in bug-report.txt), incl. template; substantive
  steps, versions and API before/after are explicit in the report itself.
- Fix (app only): maintainer 2026-07-04 "basic support for the color property...
  not yet released", dev build confirmed by reporter same day ("card color remained
  intact after editing and synchronizing"), maintainer 2026-07-05 "Will be fixed in
  1.25.0". Compare 1.24.8...1.25.3 shows cdba19c652 "feat: Dependents, Start date"
  and a0c515f487 "release: 1.25.0"; no 1.25.0 tag/F-Droid build exists, first
  F-Droid-archive build in the 1.25 line is 1.25.3 (2026-07-10).
- Before APK: 1.24.8 (reported, versionCode 1024008)
- After APK: 1.25.3 (first obtainable fixed F-Droid build; fix itself in 1.25.0)
- Cap: Deck cases = deck-644 (HOLD) + this = 2 of max 3; different cause
  (colour field dropped on update vs labels duplicated on save).

## Bug in one line
A card whose individual colour was set in the Deck web UI (API `"color": "FF5733"`)
has its colour silently cleared to `null` on the server when any unrelated field is
edited and saved in the Android app; the same edit on the website preserves it.

## Why this is wrong saved data (API-visible)
Deck REST card object carries `color`. Before-APK edit saves title/description/etc.
correctly but `color` becomes null; website + after-APK save the same fields with
`color` still "FF5733". Assert via GET card (check.json); all other asserted fields
must match across arms, isolating colour as the differing field.

## Cleartext / APK / Docker evidence (screening, source-level)
- Deck app source at tags 1.24.8 and 1.25.3:
  `app/src/main/res/xml/network_security_config.xml` =
  `<base-config cleartextTrafficPermitted="true"/>` in both. Plain
  http://10.0.2.2:<port> therefore permitted by the app itself.
- F-Droid archive lists 1.24.8 (2026-07-06) and 1.25.3 (2026-07-10):
  https://apt.izzysoft.de/fdroid/index/apk/it.niedermann.nextcloud.deck?repo=archive
  Archive entry 1.25.5 and F-Droid main 1.25.6 list ABIs incl. x86_64; exact
  1.24.8/1.25.3 ABI + signer must be verified at download-list stage (not done here).
- Sign-in requires the Nextcloud Files app (SSO library; README: Nextcloud Android
  >= 3.9.0). Files app source (master) also has usesCleartextTraffic="true" +
  cleartextTrafficPermitted="true"; current F-Droid com.nextcloud.client 35.1.1.
  This second APK is a documented requirement, same as deck-644 HOLD; unlike
  deck-644, cleartext for both apps is now source-verified.
- Server: Docker nextcloud image at/near reported 34.0.1 + Deck server app 1.18.2
  (docker/compose.yml, port 127.0.0.1:12400). Exact image tag/digest and Deck app
  install route to pin at prove time; do not guess an archive URL.

## Seed prerequisites (docker/seed.md)
- Board "Parity", stack "To do", label "Parity", one card "Parity colour card"
  with description "Seeded card", colour FF5733 set via web/API before each run.
- Reset before every run: restore card title/description/due/labels and colour
  FF5733 via API, capture API before-state. Fresh app install per arm.

## Journey (14 honest actions after sign-in, medium; same task app + website)
Neutral goal: "On the Parity board, update the card 'Parity colour card': rename it
to 'Parity colour card updated', set its description to 'Updated from Parity
journey', set a due date of the 15th of next month, and add the Parity label."
1. Tap Parity board
2. Tap card "Parity colour card"
3. Tap title / edit title
4. Type "Parity colour card updated"
5. Tap description
6. Type "Updated from Parity journey"
7. Confirm/save description  <-- any save from here is the BUG POINT on before-APK
8. Tap due date
9. Pick the 15th of next month
10. Confirm date (OK)
11. Tap labels
12. Tick label "Parity"
13. Confirm/back from labels
14. Back/save card and let it sync; then API check (check.json)

Anti-workaround: do not open any colour picker (before-APK has none for cards);
do not re-set colour on web between app save and API check. Website arm performs
steps 1-14 in the Deck web UI without touching the colour control.

## Expected vs actual
- Website + after APK (1.25.3): card color = "FF5733", title/description/due/label
  as in goal.
- Before APK (1.24.8): same fields saved, but color = null (per report, HTTP 200,
  no error shown).

## Determinism / risks
- Deterministic field-drop on update; no timing/network/offline/second-device
  dependence beyond normal sync completion before API check.
- Risk: Deck Android card-edit UI labels/order in 1.24.8 vs 1.25.3 may differ
  (start-date/dependents added in 1.25); record exact taps at prove time, keep
  field values identical across arms.
- Risk: Files-app SSO over plain http to 10.0.2.2 must work in practice
  (source permits cleartext; not run in screening). If SSO refuses http, case
  is BLOCKED, not proven.
- Risk: Nextcloud 34.0.1 Docker tag / Deck 1.18.2 app availability at prove time;
  use closest contemporary and state which, per criteria.
