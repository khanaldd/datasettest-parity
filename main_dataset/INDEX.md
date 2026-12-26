# Main dataset — all proven combined

All PROVEN / ROUTE-DEPENDENT datasets combined. Samarg direction 2026-12-23.
Each case is a separate dataset (own app/report/pack/server/verdict). All: buggy wrong 3/3, fixed right 3/3, website right.
Source of truth for verdicts: ../proved_dataset/INDEX.md.

Total: **79 cases** (folder truth 2026-12-26: 50 above-15-steps + 29 15-or-below-steps; proved_dataset has 80, one above-15 pack pending main copy; some rows pending backfill). 75 cases in ../proved_dataset/10-or-above-steps/.

Standalone dataset: each case folder contains apk/before.apk + apk/after.apk (actual APK binaries, Samarg approved 2026-12-23; companion.apk where the case needs one) plus docker config, check.json, bug report, evidence and screenshots. 102 logical APKs (98 .apk files + linkwarden-1621/1617 before/after as 64 MiB parts), ~3104 MB total in main_dataset/.

| Case | Status | Full-agent steps | Band | APK before | APK after | Companion |
|---|---|---|---|---|---|---|
| fluffychat-3997 | PROVEN | 15 | 15-or-below-steps | 198.5 MB | 206.2 MB | — |
| opentasks-923 | PROVEN | 21-26 | above-15-steps | 2.8 MB | 3.2 MB | 16.3 MB |
| davx5-3159 | PROVEN | 31 | above-15-steps | 17.9 MB | 18.2 MB | companion |
| element-1506 | PROVEN | 22 | above-15-steps | 49.5 MB | 49.9 MB | — |
| docspell-31 | PROVEN | 8 | 15-or-below-steps | 3.6 MB | 4.3 MB | — |
| k9-954 | PROVEN | 31 | above-15-steps | 10.9 MB | 11.3 MB | — |
| dhis2-58142 | PROVEN | 28 | above-15-steps | 78.2 MB | 78.2 MB | — |
| vikunja-app-29 | PROVEN | 30 | above-15-steps | 48.3 MB | 48.9 MB | — |
| wger-790 | PROVEN | 27 | above-15-steps | 44.9 MB | 44.7 MB | — |
| linkwarden-1621 | PROVEN | 27 | above-15-steps | 127.4 MB | 127.4 MB | — |
| immich-4691 | PROVEN | 26 | above-15-steps | 25.7 MB | 25.7 MB | — |
| transdroid-618 | PROVEN | 26 | above-15-steps | 3.6 MB | 3.5 MB | — |
| wger-1084 | PROVEN | 25 | above-15-steps | 100.5 MB | 100.6 MB | — |
| odk-34460 | PROVEN | 25 | above-15-steps | 13.5 MB | 17.0 MB | — |
| connectyou-104 | PROVEN | 25 (21 floor excl. DAVx5 onboarding) | above-15-steps | 1.8 MB | 1.8 MB | 15.6 MB |
| vicu-98 | PROVEN | 24 | above-15-steps | 22.3 MB | 22.4 MB | — |
| kashcal-363 | PROVEN | 24 | above-15-steps | 11.4 MB | 11.5 MB | — |
| linkwarden-1617 | PROVEN | 24 | above-15-steps | 132.8 MB (parts) | 132.7 MB (parts) | — |
| nextcloud-deck-204 | PROVEN | 24 | above-15-steps | 4.0 MB | 4.1 MB | 15.7 MB |
| jtx-1815 | PROVEN | 23 | above-15-steps | 11.0 MB | 11.3 MB | 15.6 MB |
| owncloud-4222 | PROVEN | 22 | above-15-steps | 13.5 MB | 13.4 MB | — |
| paperless-mobile-303 | ROUTE-DEPENDENT | 22 | above-15-steps | 44.4 MB | 41.2 MB | — |
| tempus-800 | PROVEN | 22 | above-15-steps | 10.1 MB | 10.6 MB | — |
| nextcloud-deck-1887 | PROVEN | 22 | above-15-steps | 19.9 MB | 20.0 MB | 39.5 MB |
| waterfly-779 | PROVEN | 22 | above-15-steps | 34.8 MB | 35.3 MB | — |
| tasks-1407 | PROVEN | 22 | above-15-steps | 26.1 MB | 27.0 MB | — |
| grocy-731 | PROVEN | 21 | above-15-steps | 18.2 MB | 18.4 MB | — |
| nextcloud-7925 | PROVEN | 21 | above-15-steps | 18.1 MB | 18.2 MB | — |
| nextcloud-talk-4248 | PROVEN | 21 | above-15-steps | 94.5 MB | 94.9 MB | — |
| nextcloud-16039 | PROVEN | 20 | above-15-steps | 39.5 MB | 73.9 MB | — |
| wger-576 | PROVEN | 20 floor (21 incl. OK dialog) | above-15-steps | 104.1 MB (parts) | 98.1 MB (parts) | — |
| nextcloud-deck-1720 | PROVEN | 20 | above-15-steps | 16.2 MB | 16.2 MB | 39.5 MB |
| etar-1904 | PROVEN | 19 floor (23 incl. month nav) | above-15-steps | 7.3 MB | 7.3 MB | 15.6 MB |
| kashcal-292 | PROVEN | 19 | above-15-steps | 10.3 MB | 10.3 MB | — |
| nextcloud-talk-2280 | PROVEN | 19 | above-15-steps | 55.7 MB | 56.2 MB | 32.8 MB |
| qbitcontroller-254 | PROVEN | 19 | above-15-steps | 5.7 MB | 6.0 MB | — |
| k9-1250 | PROVEN | 17-21 floor | above-15-steps | 3.8 MB | 4.2 MB | — |
| jtx-1583 | PROVEN | ~18 (no locked enumeration in folder) | above-15-steps | 10.5 MB | 11.0 MB | 15.6 MB |
| invoiceninja-663 | PROVEN | 18 | above-15-steps | 48.3 MB | 48.5 MB | — |
| lespas-105 | PROVEN | 18 | above-15-steps | 41.2 MB | 41.4 MB | — |
| paperless-mobile-596 | PROVEN | 18 | above-15-steps | 100.5 MB (parts) | 100.6 MB (parts) | — |
| seadroid-901 | PROVEN | 16 | above-15-steps | 18.2 MB | 18.2 MB | — |
| immich-26280 | PROVEN | 16 | above-15-steps | 67.8 MB | 67.1 MB | — |
| pinkt-335 | PROVEN | 16 | above-15-steps | 4.3 MB | 4.5 MB | — |
| tempus-969 | PROVEN | 16 | above-15-steps | 10.1 MB | 10.6 MB | — |
| simplecalendar-571 | PROVEN | 36 | above-15-steps | 5.6 MB | 5.7 MB | 15.6 MB |
| capy-983 | PROVEN | 15 | 15-or-below-steps | 8.5 MB | 8.5 MB | — |
| lagrange-288 | ROUTE-DEPENDENT | 15 | 15-or-below-steps | 29.0 MB | 29.5 MB | — |
| openhab-1107 | PROVEN | 14 | 15-or-below-steps | 4.9 MB | 5.4 MB | — |
| paperless-mobile-120 | PROVEN | 14 | 15-or-below-steps | 54.1 MB | 54.4 MB | — |
| shiori-49 | PROVEN | 14 | 15-or-below-steps | 15.1 MB | 15.1 MB | — |
| shiori-53 | PROVEN | 12 | 15-or-below-steps | 3.1 MB (part1) | 3.9 MB (part1) | Firefox companion pinned in case.json (in-runner download, >100MB) |
| qbitcontroller-108 | PROVEN | 13 | 15-or-below-steps | 4.7 MB | 4.1 MB | — |
| element-1757 | PROVEN | 11 | 15-or-below-steps | 49.5 MB | 50.7 MB | — |
| kitshn-352 | PROVEN | 11 | 15-or-below-steps | 7.6 MB | 7.6 MB | — |
| moememos-399 | PROVEN | 11 | 15-or-below-steps | 4.0 MB | 4.1 MB | — |
| nextcloud-notes-1104 | PROVEN | 12 | 15-or-below-steps | 6.8 MB | 6.7 MB | 15.7 MB |
| owncloud-1842 | PROVEN | 11 | 15-or-below-steps | 3.8 MB | 4.1 MB | — |
| tremotesf-292 | PROVEN | 10 | 15-or-below-steps | 3.6 MB | 3.4 MB | — |
| tremotesf-53 | PROVEN | 10 | 15-or-below-steps | 11.9 MB | 33.3 MB | — |
| squeezer-694 | PROVEN | 8 | 15-or-below-steps | 4.0 MB | 3.9 MB | — |
| openhab-3530 | PROVEN | 7 | 15-or-below-steps | 7.7 MB | 7.7 MB | — |
| tremotesf-294 | PROVEN | 7 | 15-or-below-steps | 3.6 MB | 3.4 MB | — |
| lissen-337 | ROUTE-DEPENDENT | 8-10 | 15-or-below-steps | 71.3 MB | 71.3 MB | — |
| etar-1686 | PROVEN | 27 | above-15-steps | 7.5 MB | 7.5 MB | DAVx5 |
| avocook-129 | PROVEN | 15 | 15-or-below-steps | 134.5 MB (parts) | 134.8 MB (parts) | — |
| nextcloud-talk-5420 | PROVEN | 21 | above-15-steps | 111.4 MB (parts) | 111.4 MB (parts) | — |
| piwigo-166 | PROVEN | 19 | above-15-steps | 26.9 MB | 26.9 MB | — |
| piwigo-139 | PROVEN | 19 | above-15-steps | 26.2 MB | 25.7 MB | — |
| koharia-100 | PROVEN | 10 |
| lespas-40 | PROVEN | 12 |
| wger-990 | PROVEN | 11 | 15-or-below-steps | 98.4 MB (parts) | 100.2 MB (parts) | — |
| koharia-72 | PROVEN | 11 | 15-or-below-steps | 26.8 MB | 27.2 MB | — |
| readyou-398 | PROVEN | 12 | 15-or-below-steps | 5.5 MB | 4.9 MB | — |
