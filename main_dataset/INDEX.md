# Main dataset — all proven combined

All PROVEN / ROUTE-DEPENDENT datasets combined, only proven ones. Samarg direction 2026-12-23.
Each case is a separate dataset (own app/report/pack/server/verdict). All: buggy wrong 3/3, fixed right 3/3, website right.
Source of truth for verdicts: ../proved_dataset/INDEX.md.

Total: **39 cases — 37 PROVEN + 2 ROUTE-DEPENDENT** (lagrange-288, paperless-mobile-303).
Bands: 11 above-15-steps, 28 15-or-below-steps. 26 cases in ../proved_dataset/10-or-above-steps/.

Standalone dataset: each case folder contains apk/before.apk + apk/after.apk (actual APK binaries, Samarg approved 2026-12-23; companion.apk where the case needs one) plus docker config, check.json, bug report, evidence and screenshots. 84 logical APKs (82 .apk files + linkwarden-1621 before/after as 64 MiB parts), 2233.5 MB total in main_dataset/. Band folders use older verified post-sign-in step counts; full-agent floor audit is in ../proved_dataset/INDEX.md.

| Case | Status | Steps | Band | APK before | APK after | Companion |
|---|---|---|---|---|---|---|
| linkwarden-1621 | PROVEN | 27 | above-15-steps | 127.4 MB | 127.4 MB | — |
| grocy-731 | PROVEN | 21 | above-15-steps | 18.2 MB | 18.4 MB | — |
| etar-1904 | PROVEN | 19 floor (23 incl. month nav) | above-15-steps | 7.3 MB | 7.3 MB | 15.6 MB |
| jtx-1583 | PROVEN | ~18 | above-15-steps | 10.5 MB | 11.0 MB | 15.6 MB |
| nextcloud-16039 | PROVEN | 18 | above-15-steps | 39.5 MB | 73.9 MB | — |
| owncloud-4222 | PROVEN | 18 | above-15-steps | 13.5 MB | 13.4 MB | — |
| invoiceninja-663 | PROVEN | 18 | above-15-steps | 48.3 MB | 48.5 MB | — |
| paperless-mobile-303 | ROUTE-DEPENDENT | 16 | above-15-steps | 44.4 MB | 41.2 MB | — |
| tempus-800 | PROVEN | 17 | above-15-steps | 10.1 MB | 10.6 MB | — |
| vicu-98 | PROVEN | 16 | above-15-steps | 22.3 MB | 22.4 MB | — |
| seadroid-901 | PROVEN | 16 | above-15-steps | 18.2 MB | 18.2 MB | — |
| capy-983 | PROVEN | 10 | 15-or-below-steps | 8.5 MB | 8.5 MB | — |
| element-1757 | PROVEN | 5-6 pack | 15-or-below-steps | 49.5 MB | 50.7 MB | — |
| immich-26280 | PROVEN | 11 | 15-or-below-steps | 67.8 MB | 67.1 MB | — |
| immich-4691 | PROVEN | 13 | 15-or-below-steps | 25.7 MB | 25.7 MB | — |
| jtx-1815 | PROVEN | 15 | 15-or-below-steps | 11.0 MB | 11.3 MB | 15.6 MB |
| kashcal-292 | PROVEN | 11 | 15-or-below-steps | 10.3 MB | 10.3 MB | — |
| kashcal-363 | PROVEN | 12 | 15-or-below-steps | 11.4 MB | 11.5 MB | — |
| kitshn-352 | PROVEN | 7 pack | 15-or-below-steps | 7.6 MB | 7.6 MB | — |
| lagrange-288 | ROUTE-DEPENDENT | 8 | 15-or-below-steps | 29.0 MB | 29.5 MB | — |
| lespas-105 | PROVEN | 12 | 15-or-below-steps | 41.2 MB | 41.4 MB | — |
| moememos-399 | PROVEN | 6 | 15-or-below-steps | 4.0 MB | 4.1 MB | — |
| nextcloud-7925 | PROVEN | 15 | 15-or-below-steps | 18.1 MB | 18.2 MB | — |
| nextcloud-deck-1720 | PROVEN | 11 | 15-or-below-steps | 16.2 MB | 16.2 MB | 39.5 MB |
| nextcloud-deck-1887 | PROVEN | 12 | 15-or-below-steps | 19.9 MB | 20.0 MB | 39.5 MB |
| nextcloud-talk-2280 | PROVEN | 13 | 15-or-below-steps | 55.7 MB | 56.2 MB | 32.8 MB |
| nextcloud-talk-4248 | PROVEN | 15 | 15-or-below-steps | 94.5 MB | 94.9 MB | — |
| openhab-3530 | PROVEN | 3 pack | 15-or-below-steps | 7.7 MB | 7.7 MB | — |
| paperless-mobile-120 | PROVEN | 8 | 15-or-below-steps | 54.1 MB | 54.4 MB | — |
| pinkt-335 | PROVEN | 10 | 15-or-below-steps | 4.3 MB | 4.5 MB | — |
| qbitcontroller-108 | PROVEN | 7 pack | 15-or-below-steps | 4.7 MB | 4.1 MB | — |
| qbitcontroller-254 | PROVEN | 14 | 15-or-below-steps | 5.7 MB | 6.0 MB | — |
| shiori-49 | PROVEN | 10 | 15-or-below-steps | 15.1 MB | 15.1 MB | — |
| squeezer-694 | PROVEN | 6-9 pack | 15-or-below-steps | 4.0 MB | 3.9 MB | — |
| tempus-969 | PROVEN | 7 pack | 15-or-below-steps | 10.1 MB | 10.6 MB | — |
| transdroid-618 | PROVEN | 5 pack | 15-or-below-steps | 3.6 MB | 3.5 MB | — |
| tremotesf-292 | PROVEN | 7-8 pack | 15-or-below-steps | 3.6 MB | 3.4 MB | — |
| tremotesf-294 | PROVEN | 2-3 pack | 15-or-below-steps | 3.6 MB | 3.4 MB | — |
| tremotesf-53 | PROVEN | 8 pack | 15-or-below-steps | 11.9 MB | 33.3 MB | — |
