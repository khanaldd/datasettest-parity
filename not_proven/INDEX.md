# Not proven

Completed proof attempts that did NOT prove. Not counted as proved.

Total: **29 cases** (folder truth; some older rows pending backfill).

| case | status | buggy wrong | fixed right | website right | verified steps | run |
|---|---|---|---|---|---|---|
| openhab-1658 | NOT_PROVEN | 0/3 | 3/3 | False | — | https://github.com/khanaldd/datasettest-parity/actions/runs/51320350728 |
| kashcal-340 | NOT_PROVEN (CONT8A: buggy wrong 3/3 no-email seed, fixed organizer absent 0/3, website right) | 3/3 | 0/3 | True | 11 | https://github.com/khanaldd/datasettest-parity/actions/runs/51762229640 |
| vicu-99 | NOT_PROVEN | 0/3 | 3/3 | True | 14 | https://github.com/khanaldd/datasettest-parity/actions/runs/51475489422 |
| jtx-1366 | NOT_PROVEN | 0/3 | 3/3 | False | 12 | https://github.com/khanaldd/datasettest-parity/actions/runs/51471146370 |
| simplecalendar-2103 | NOT_PROVEN | — | — | False | 20-24 | website kill-check failed at 3 Nextcloud pins; APK arms not run |
| waterfly-795 | NOT_PROVEN | 0/3 | 3/3 | True | 15 | https://github.com/khanaldd/datasettest-parity/actions/runs/51618346031 |
| tasks-1672 | NOT_PROVEN (oracle-impossible: NC Tasks 0.18.1 has no global tag rename) | — | — | False | — | https://github.com/khanaldd/datasettest-parity/actions/runs/51716688725 |
| paperless-mobile-634 | NOT_PROVEN (missing-save: buggy PATCH Bad Request, nothing saves) | — | 1/1 explore | True | 19-21 claimed, not verified (class failed first) | https://github.com/khanaldd/datasettest-parity/actions/runs/51720713891 |
| readyou-562 | NOT_PROVEN (buggy route disabled in official 0.9.11; GReader support shipped in fixed 0.9.12) | — | — | True | 12-14 claimed, not verified (route unavailable) | https://github.com/khanaldd/datasettest-parity/actions/runs/51747308462 |
| nextcloud-notes-1205 | NOT_PROVEN (buggy saves right title Test.txt x4 explores) | 0/4 explore | — | False | 11-14 claimed, not verified (buggy right) | https://github.com/khanaldd/datasettest-parity/actions/runs/51748679935 |
| invoiceninja-596 | NOT_PROVEN (buggy saves USD 3/3; React oracle cannot set invoice_currency_id) | 0/3 | 3/3 | False | 18 | https://github.com/khanaldd/datasettest-parity/actions/runs/51752270768 |
| jtx-blank-collection | NOT_PROVEN (blank entry local-only, no blank VTODO syncs) | 0/2 explore | — | True | ~16 claimed | https://github.com/khanaldd/datasettest-parity/actions/runs/51741932638 |
| opentasks-829 | NOT_PROVEN (buggy 1.1.20 right; beta/companion gate) | 0/4 explore | — | True | ~20 claimed | https://github.com/khanaldd/datasettest-parity/actions/runs/51760321127 |
| lespas-174 | NOT_PROVEN (CONT2B1: buggy wrong, fixed also ~now on add-photos + gallery Moving routes) | 3/3 full + explore | 0/3 | True | 14-16 claimed, not verified (fixed failed) | https://github.com/khanaldd/datasettest-parity/actions/runs/51771791705 |
| jellyfin-565 | NOT_PROVEN (CONT2B1: buggy saves right 6min with subtitles x5 explores + server 10.8.13) | 0/6 explore | — | True | 13-16 claimed, not verified (buggy right) | https://github.com/khanaldd/datasettest-parity/actions/runs/51763073942 |
| dhis2-77368 | NOT_PROVEN (website oracle invalid: web Capture 2.42.4 Alpha/Beta chip requiredError persists variant A+B, 2.42.7.1 Y absent, Tracker Capture 2.41 Y ng-hide ng-invalid-required) | — | — | False | ~20 claimed, not verified (oracle invalid) | https://github.com/khanaldd/datasettest-parity/actions/runs/51756542129 (also 51733408479, 51735288685, 51738117707, 51742881628) |
| opentasks-975 | NOT_PROVEN (CONTINUE-3D-RERUN: buggy crashes on task tap/checkbox/long-press before save, server desc stays full; create identical buggy/fixed) | 0/3 explore | — | True | 16-19 claimed, not verified (crash) | https://github.com/khanaldd/datasettest-parity/actions/runs/51781563497 |
| tokodon-514304 | NOT_PROVEN (CONTINUE-3D-RERUN: 25.12.2/25.12.3 Android APK pair unavailable KDE stable/nightly/archive; Mastodon https blocker) | — | — | — | ~14 claimed, not verified (no pair) | no CI run possible |
| transmissionremote-78 | NOT_PROVEN (CONT2F-RETRY oracle-impossible: app buggy wrong 3/3 fixed right 3/3, Transmission WebUI 3.00+4.0.6 has no add-tracker) | 3/3 | 3/3 | False | 10-12 claimed, not verified (oracle impossible) | https://github.com/khanaldd/datasettest-parity/actions/runs/51335655773 (website 51781335122, 51785116820) |
| nextcloud-deck-354 | NOT_PROVEN | 27 | 3/3 | 0/3 | True | https://github.com/khanaldd/datasettest-parity/actions/runs/51788260748 |
| calendula-248 | NOT_PROVEN | 37 | 3/3 | 0/3 | True | https://github.com/khanaldd/datasettest-parity/actions/runs/51785573951 |
| tasks-3011 | NOT_PROVEN (CONTINUE-3B: buggy 15.7.2 saves right CATEGORIES 3/3 full; 1 explore wrong) | 0/3 | 3/3 | True | 16-19 claimed, not verified | https://github.com/khanaldd/datasettest-parity/actions/runs/51758609870 |
| mealie-54 | NOT_PROVEN (CONTINUE-3B: buggy Save creates no server mealplan entry x3 explores; website scale 2.0) | 0/3 explore | — | True | 16-18 claimed, not verified | https://github.com/khanaldd/datasettest-parity/actions/runs/51800423333 |
| nextcloud-5416 | NOT_PROVEN (CONT2F-RETRY clean-block: buggy 3.10.1 directEditing/create 403, no file saved on NC 18.0.0/18.0.4; fixed right, website right) | 0/2 explore | 1/1 explore | True | 10-12 claimed, not verified (buggy never saves) | https://github.com/khanaldd/datasettest-parity/actions/runs/51796979457 (fixed 51793077741, website 51738480853) |
