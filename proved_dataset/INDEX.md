# Proved dataset

Only PROVEN / ROUTE-DEPENDENT cases. NOT PROVEN in ../not_proven/ (29 cases).

Total: **80 cases — 77 PROVEN + 3 ROUTE-DEPENDENT** (folder truth 2026-12-26: 51 above-15 + 29 15-or-below; some rows pending backfill) (lagrange-288, lissen-337, paperless-mobile-303).
All: buggy wrong 3/3, fixed right 3/3, website right, second route checked.

Step = one agent action in the app, login included (type username + type password + tap Login = 3, plus server entry/navigation/selector/confirm/scroll). Bands below use full-agent floor counts (CONTINUE-7 audit, 2026-12-25); exactly 15 goes in 15-or-below-steps.

## Folders
- `above-15-steps/` — 51 cases (50 PROVEN + 1 ROUTE-DEPENDENT)
- `15-or-below-steps/` — 29 cases (27 PROVEN + 2 ROUTE-DEPENDENT)
- `10-or-above-steps/` — 75 cases with full-agent steps >=10 (APKs + config)

## above-15-steps (51)

| case | status | buggy wrong | fixed right | website right | full-agent steps | run |
|---|---|---|---|---|---|---|
| opentasks-923 | PROVEN | 3/3 | 3/3 | True | 21-26 | https://github.com/khanaldd/datasettest-parity/actions/runs/51778778862 |
| davx5-3159 | PROVEN | 3/3 | 3/3 | True | 31 | https://github.com/khanaldd/datasettest-parity/actions/runs/51775893989 |
| element-1506 | PROVEN | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51770557788 |
| k9-954 | PROVEN | 3/3 | 3/3 | True | 31 | https://github.com/khanaldd/datasettest-parity/actions/runs/51741091874 |
| dhis2-58142 | PROVEN | 3/3 | 3/3 | True | 28 | https://github.com/khanaldd/datasettest-parity/actions/runs/51773898856 |
| vikunja-app-29 | PROVEN | 3/3 | 3/3 | True | 30 | https://github.com/khanaldd/datasettest-parity/actions/runs/51775022591 |
| wger-790 | PROVEN | 3/3 | 3/3 | True | 27 | https://github.com/khanaldd/datasettest-parity/actions/runs/51735681587 |
| linkwarden-1621 | PROVEN | 3/3 | 3/3 | True | 27 | https://github.com/khanaldd/datasettest-parity/actions/runs/51724324443 |
| immich-4691 | PROVEN | 3/3 | 3/3 | True | 26 | https://github.com/khanaldd/datasettest-parity/actions/runs/51547710644 |
| transdroid-618 | PROVEN | 3/3 | 3/3 | True | 26 | https://github.com/khanaldd/datasettest-parity/actions/runs/51375615422 |
| wger-1084 | PROVEN | 3/3 | 3/3 | True | 25 | https://github.com/khanaldd/datasettest-parity/actions/runs/51736335961 |
| odk-34460 | PROVEN | 3/3 | 3/3 | True | 25 | https://github.com/khanaldd/datasettest-parity/actions/runs/51750194127 |
| connectyou-104 | PROVEN | 3/3 | 3/3 | True | 25 (21 floor excl. DAVx5 onboarding) | https://github.com/khanaldd/datasettest-parity/actions/runs/51752287182 |
| vicu-98 | PROVEN | 3/3 | 3/3 | True | 24 | https://github.com/khanaldd/datasettest-parity/actions/runs/51456807332 |
| kashcal-363 | PROVEN | 3/3 | 3/3 | True | 24 | https://github.com/khanaldd/datasettest-parity/actions/runs/51435929805 |
| linkwarden-1617 | PROVEN | 3/3 | 3/3 | True | 24 | https://github.com/khanaldd/datasettest-parity/actions/runs/51731503165 |
| nextcloud-deck-204 | PROVEN | 3/3 | 3/3 | True | 24 | https://github.com/khanaldd/datasettest-parity/actions/runs/51754853943 |
| jtx-1815 | PROVEN | 3/3 | 3/3 | True | 23 | https://github.com/khanaldd/datasettest-parity/actions/runs/51463596037 |
| owncloud-4222 | PROVEN | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51378911394 |
| paperless-mobile-303 | ROUTE-DEPENDENT | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51481971492 |
| tempus-800 | PROVEN | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51446502158 |
| nextcloud-deck-1887 | PROVEN | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51463238580 |
| waterfly-779 | PROVEN | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51733728152 |
| tasks-1407 | PROVEN | 3/3 | 3/3 | True | 22 | https://github.com/khanaldd/datasettest-parity/actions/runs/51759910610 |
| grocy-731 | PROVEN | 3/3 | 3/3 | True | 21 | https://github.com/khanaldd/datasettest-parity/actions/runs/51471783259 |
| nextcloud-7925 | PROVEN | 3/3 | 3/3 | True | 21 | https://github.com/khanaldd/datasettest-parity/actions/runs/51467504485 |
| nextcloud-talk-4248 | PROVEN | 3/3 | 3/3 | True | 21 | https://github.com/khanaldd/datasettest-parity/actions/runs/51527720669 |
| nextcloud-16039 | PROVEN | 3/3 | 3/3 | True | 20 | https://github.com/khanaldd/datasettest-parity/actions/runs/51513366162 |
| wger-576 | PROVEN | 3/3 | 3/3 | True | 20 floor (21 incl. OK dialog) | https://github.com/khanaldd/datasettest-parity/actions/runs/51753976266 |
| nextcloud-deck-1720 | PROVEN | 3/3 | 3/3 | True | 20 | https://github.com/khanaldd/datasettest-parity/actions/runs/51478823057 |
| etar-1904 | PROVEN | 3/3 | 3/3 | True | 19 floor (23 incl. month nav) | https://github.com/khanaldd/datasettest-parity/actions/runs/51715324106 |
| kashcal-292 | PROVEN | 3/3 | 3/3 | True | 19 | https://github.com/khanaldd/datasettest-parity/actions/runs/51435904119 |
| nextcloud-talk-2280 | PROVEN | 3/3 | 3/3 | True | 19 | https://github.com/khanaldd/datasettest-parity/actions/runs/51508351917 |
| qbitcontroller-254 | PROVEN | 3/3 | 3/3 | True | 19 | https://github.com/khanaldd/datasettest-parity/actions/runs/51415056531 |
| k9-1250 | PROVEN | 3/3 | 3/3 | True | 17-21 floor | https://github.com/khanaldd/datasettest-parity/actions/runs/51734402313 |
| jtx-1583 | PROVEN | 3/3 | 3/3 | True | ~18 (no locked enumeration in folder) | https://github.com/khanaldd/datasettest-parity/actions/runs/51609151829 |
| invoiceninja-663 | PROVEN | 3/3 | 3/3 | True | 18 | https://github.com/khanaldd/datasettest-parity/actions/runs/51725399245 |
| lespas-105 | PROVEN | 3/3 | 3/3 | True | 18 | https://github.com/khanaldd/datasettest-parity/actions/runs/51493641388 |
| paperless-mobile-596 | PROVEN | 3/3 | 3/3 | True | 18 floor | https://github.com/khanaldd/datasettest-parity/actions/runs/51739620063 |
| seadroid-901 | PROVEN | 3/3 | 3/3 | True | 16 | https://github.com/khanaldd/datasettest-parity/actions/runs/51726168449 |
| immich-26280 | PROVEN | 3/3 | 3/3 | True | 16 | https://github.com/khanaldd/datasettest-parity/actions/runs/51511923505 |
| pinkt-335 | PROVEN | 3/3 | 3/3 | True | 16 | https://github.com/khanaldd/datasettest-parity/actions/runs/51341277842 |
| tempus-969 | PROVEN | 3/3 | 3/3 | True | 16 | https://github.com/khanaldd/datasettest-parity/actions/runs/51368606682 |
| simplecalendar-571 | PROVEN | 3/3 | 3/3 | True | 36 | https://github.com/khanaldd/datasettest-parity/actions/runs/51730293759 |

## 15-or-below-steps (29 folder truth; rows pending backfill)

| case | status | buggy wrong | fixed right | website right | full-agent steps | run |
|---|---|---|---|---|---|---|
| fluffychat-3997 | PROVEN | 3/3 | 3/3 | True | 15 | https://github.com/khanaldd/datasettest-parity/actions/runs/51794435344 |
| docspell-31 | PROVEN | 3/3 | 3/3 | True | 8 | https://github.com/khanaldd/datasettest-parity/actions/runs/51754209832 |
| capy-983 | PROVEN | 3/3 | 3/3 | True | 15 | https://github.com/khanaldd/datasettest-parity/actions/runs/51444142418 |
| lagrange-288 | ROUTE-DEPENDENT | 3/3 | 3/3 | True | 15 | https://github.com/khanaldd/datasettest-parity/actions/runs/51471787056 |
| openhab-1107 | PROVEN | 3/3 | 3/3 | True | 14 | https://github.com/khanaldd/datasettest-parity/actions/runs/51758633652 |
| paperless-mobile-120 | PROVEN | 3/3 | 3/3 | True | 14 | https://github.com/khanaldd/datasettest-parity/actions/runs/51369677153 |
| shiori-49 | PROVEN | 3/3 | 3/3 | True | 14 | https://github.com/khanaldd/datasettest-parity/actions/runs/51343132155 |
| qbitcontroller-108 | PROVEN | 3/3 | 3/3 | True | 13 | https://github.com/khanaldd/datasettest-parity/actions/runs/51340119715 |
| nextcloud-notes-1104 | PROVEN | 3/3 | 3/3 | True | 12 | https://github.com/khanaldd/datasettest-parity/actions/runs/51763154390 |
| shiori-53 | PROVEN | 3/3 | 3/3 | True | 12 | https://github.com/khanaldd/datasettest-parity/actions/runs/51812593243 |
| element-1757 | PROVEN | 3/3 | 3/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51356312125 |
| kitshn-352 | PROVEN | 3/3 | 3/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51336637711 |
| moememos-399 | PROVEN | 3/3 | 3/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51279531639 |
| owncloud-1842 | PROVEN | 3/3 | 3/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51748669533 |
| tremotesf-292 | PROVEN | 3/3 | 3/3 | True | 10 | https://github.com/khanaldd/datasettest-parity/actions/runs/51267232257 |
| tremotesf-53 | PROVEN | 3/3 | 3/3 | True | 10 | https://github.com/khanaldd/datasettest-parity/actions/runs/51275826351 |
| squeezer-694 | PROVEN | 3/3 | 3/3 | True | 8 | https://github.com/khanaldd/datasettest-parity/actions/runs/51330356415 |
| openhab-3530 | PROVEN | 3/3 | 3/3 | True | 7 | https://github.com/khanaldd/datasettest-parity/actions/runs/51330858503 |
| tremotesf-294 | PROVEN | 3/3 | 3/3 | True | 7 | https://github.com/khanaldd/datasettest-parity/actions/runs/51316967447 |

Integrity audit (CONTINUE-7R, 2026-12-25): all 39 verdict.json show buggy wrong 3/3, fixed right 3/3, website right, second route checked; 37 PROVEN + 2 ROUTE-DEPENDENT (route-dependent not counted proven). APKs present in main_dataset/ for all 39 (linkwarden-1621 as 64 MiB parts) and in 10-or-above-steps/ for all 36 there. Known defects: stale pre-prove metadata in some case.json/check.json/AUDIT.md; capy-983 and vicu-98 second route is same route repeated; jtx-1583 has no locked step enumeration in its folder.
| lissen-337 | ROUTE-DEPENDENT | 3/3 | 3/3 | True | 8-10 | https://github.com/khanaldd/datasettest-parity/actions/runs/51736144458 |
| etar-1686 | PROVEN | 3/3 | 3/3 | True | 27 | https://github.com/khanaldd/datasettest-parity/actions/runs/51757114764 |
| avocook-129 | PROVEN | 3/3 | 3/3 | True | 15 | https://github.com/khanaldd/datasettest-parity/actions/runs/51750221600 |
| nextcloud-talk-5420 | PROVEN | 3/3 | 3/3 | True | 21 | https://github.com/khanaldd/datasettest-parity/actions/runs/51762453320 |
| piwigo-166 | PROVEN | 3/3 | 3/3 | True | 19 | https://github.com/khanaldd/datasettest-parity/actions/runs/51768595633 |
| piwigo-139 | PROVEN | 3/3 | 3/3 | True | 19 | https://github.com/khanaldd/datasettest-parity/actions/runs/51789903035 |
| koharia-100 | PROVEN | 3/3 | 3/3 | True | 10 | https://github.com/khanaldd/datasettest-parity/actions/runs/51766842887 |
| lespas-40 | PROVEN | 3/3 | 3/3 | True | 12 | https://github.com/khanaldd/datasettest-parity/actions/runs/51771562928 |
| wger-990 | PROVEN | 3/3 | 3/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51800894283 |
| koharia-72 | PROVEN | 3/3 | 3/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51821772051 |
| readyou-398 | PROVEN | 3/3 | 3/3 | True | 12 | https://github.com/khanaldd/datasettest-parity/actions/runs/51924911413 |
