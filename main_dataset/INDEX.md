# Main dataset — all proven combined

All PROVEN datasets combined (hunt waves 2026-12-22 + 2026-12-23), only proven ones. Samarg direction 2026-12-23.
Each case is a separate dataset (own app/report/pack/server/verdict). All: buggy wrong 3/3, fixed right 3/3, website right.
Source of truth for verdicts: ../proved_dataset/INDEX.md. Priority 10+ step set: PRIORITY-10.md.

Standalone dataset: each case folder contains apk/before.apk + apk/after.apk (actual APK binaries, Samarg approved 2026-12-23) plus docker config, check.json, bug report, evidence and screenshots. No companion APKs were used for these 20 cases. 40 APK paths, 534.4 MB total (36 unique, tempus/tremotesf pairs deduped in git).

| Case | Steps | Band | APK before | APK after |
|---|---|---|---|---|
| jtx-1815 | 15 verified | 15-or-below-steps |
| tempus-800 | 17 verified | above-15-steps | 10.5 MB | 11.2 MB |
| vicu-98 | 16 verified | above-15-steps |
| paperless-mobile-303 | 16 verified ROUTE-DEPENDENT | above-15-steps | 46.5 MB | 43.2 MB |
| lespas-105 | 12 verified | 15-or-below-steps | 43.2 MB | 43.4 MB |
| qbitcontroller-254 | 14 verified (pack 16) | 15-or-below-steps | 6.0 MB | 6.3 MB |
| pinkt-335 | 10 verified (pack 15) | 15-or-below-steps | 4.5 MB | 4.7 MB |
| lagrange-288 | 8 verified | 15-or-below-steps |
| moememos-399 | 6 verified, BELOW 10 (pack 14) | 15-or-below-steps | 4.2 MB | 4.3 MB |
| owncloud-4222 | 18 verified (pack 14) | above-15-steps | 14.1 MB | 14.0 MB |
| kashcal-363 | 12 verified | 15-or-below-steps | 12.0 MB | 12.0 MB |
| kashcal-292 | 11 verified | 15-or-below-steps | 10.8 MB | 10.8 MB |
| shiori-49 | 10 verified (pack 11) | 15-or-below-steps | 15.9 MB | 15.9 MB |
| capy-983 | 10 verified | 15-or-below-steps | 8.9 MB | 8.9 MB |
| paperless-mobile-120 | 8 verified, BELOW 10 (pack 10) | 15-or-below-steps | 56.7 MB | 57.0 MB |
| tremotesf-53 | 8 pack | 15-or-below-steps | 12.5 MB | 34.9 MB |
| tremotesf-292 | 7-8 pack | 15-or-below-steps | 3.8 MB | 3.6 MB |
| kitshn-352 | 7 pack | 15-or-below-steps | 8.0 MB | 8.0 MB |
| qbitcontroller-108 | 7 pack | 15-or-below-steps | 4.9 MB | 4.3 MB |
| tempus-969 | 7 pack | 15-or-below-steps | 10.5 MB | 11.2 MB |
| squeezer-694 | 6-9 pack | 15-or-below-steps | 4.2 MB | 4.1 MB |
| element-1757 | 5-6 pack | 15-or-below-steps | 51.9 MB | 53.2 MB |
| transdroid-618 | 5 pack | 15-or-below-steps | 3.8 MB | 3.7 MB |
| openhab-3530 | 3 pack | 15-or-below-steps | 8.0 MB | 8.1 MB |
| tremotesf-294 | 2-3 pack | 15-or-below-steps | 3.8 MB | 3.6 MB |
| nextcloud-deck-1887 | 12 verified | 15-or-below-steps | 20.9 MB | 21.0 MB |
| nextcloud-7925 | 15 verified | 15-or-below-steps | 19.0 MB | 19.1 MB |
| nextcloud-deck-1720 | 11 verified | 15-or-below-steps | 17.0 MB | 17.0 MB |
| nextcloud-talk-2280 | 13 verified | 15-or-below-steps | 58.4 MB | 58.9 MB |
| immich-26280 | 11 verified | 15-or-below-steps | 71.1 MB | 70.4 MB |
| nextcloud-16039 | 18 verified | above-15-steps | 41.4 MB | 77.4 MB |
| nextcloud-talk-4248 | 15 verified | 15-or-below-steps | 99.1 MB | 99.5 MB |

Total: 24 proven. 0 with 10+ steps, 3 above 15.
