# Validation — PROVEN

- Case: dhis2-58142
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51773898856
- Artifact: evidence-dhis2-58142-full-51773898856 (id 17846986293)
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"attribute_option_combo": null}}
- Bug: DHIS2 Android Capture 2.9.1 (com.dhis2, versionCode 129) does not store the selected attribute option combination (Implementing partner = Parity Partner A) on the tracker event; sync is rejected / no event reaches the server (attribute_option_combo null/absent, event_present=false, tei_present=true, sync_error_seen=true, partner combo prompt seen) 3/3. Fixed 2.9.1.1 (versionCode 131) saves a COMPLETED event with attribute_option_combo=Parity Partner A (aoc_uid I6vnSPmx32a) 3/3, and the web Capture website saves Parity Partner A (right). Second route (buggy, AOC selected after data elements) also null/absent.
- Verified steps: 28 agent actions incl. login, from the full-run log buggy-1 STEP list: 1 type server URL, 2 type username, 3 type password, 4 tap Log in, 5 type first name, 6 type last name, 7 type age, 8 type village, 9 tap search FAB, 10 tap Create new (register after search), 11 confirm enrollment date (Accept), 12 tap Next (enrollment section), 13 tap save FAB, 14 tap New event, 15 tap Add new (event menu), 16 open Implementing partner selector, 17 select Parity Partner A, 18 tap NEXT (new event), 19 type Visit reason, 20 type Weight kg, 21 type Temperature, 22 type Visit notes, 23 tap Complete FAB, 24 confirm complete, 25 tap Cancel (partner combo prompt, buggy only), 26 tap Cancel (generate new event), 27 tap sync (dashboard), 28 confirm sync (Send). Raw log count 33: STEP 29-33 are five repeated `tap Sync (settings section)` harness resync-verification re-taps after dashboard sync was already triggered and confirmed, excluded like other resync polls. Fixed arm is 27 (no partner-combo prompt). Above-15 either way. Excluded as harness seeding/verification: metadata seed, API polls/readbacks.
- Server: dhis2/core:2.40.3 + postgis (docker/compose.yml, port 12942), blank DB, fixed-UID metadata seed (docker/seed.py, docker/seed.md).
- APKs: buggy 78,217,055 B sha256 ada6e395900ced6ac0f947bd4632cae4cb289ceaa0dd363fc94b4721d6501f2d; fixed 78,217,055 B sha256 4c531cec637d6421487fcc66a33b2fa197c6307582c6cda17e9f5bade072ba80 (identical size, hashes differ); same signer CN=DHIS 2 (evidence/buggy-badging.txt, fixed-badging.txt, *-signer.txt). apk/before.apk + apk/after.apk in main_dataset and 10-or-above-steps copies via publish-apks workflow.
- Screenshots: evidence/screenshots/ holds the non-zero PNGs from the artifact (buggy/fixed/second-route login-filled showing v2.9.1 / v2.9.1.1, web Capture before/after-save and AOC-picked). Post-login Android screencaps in the artifact are 0-byte files, so no post-login app screenshot is claimed; UI dumps and verdict detail in the full artifact are the app-side evidence.

| run | before | after | detail |
|---|---|---|---|
| buggy-1 | {"attribute_option_combo": null} | {"attribute_option_combo": null} | event_present=False tei_present=True status=None sync_error=True |
| buggy-2 | {"attribute_option_combo": null} | {"attribute_option_combo": null} | event_present=False tei_present=True status=None sync_error=True |
| buggy-3 | {"attribute_option_combo": null} | {"attribute_option_combo": null} | event_present=False tei_present=True status=None sync_error=True |
| fixed-1 | {"attribute_option_combo": null} | {"attribute_option_combo": "Parity Partner A"} | event_present=True tei_present=True status=COMPLETED sync_error=False |
| fixed-2 | {"attribute_option_combo": null} | {"attribute_option_combo": "Parity Partner A"} | event_present=True tei_present=True status=COMPLETED sync_error=False |
| fixed-3 | {"attribute_option_combo": null} | {"attribute_option_combo": "Parity Partner A"} | event_present=True tei_present=True status=COMPLETED sync_error=False |
| second-route | {"attribute_option_combo": null} | {"attribute_option_combo": null} | event_present=False tei_present=True status=None sync_error=True |
| website | {"attribute_option_combo": null} | {"attribute_option_combo": "Parity Partner A"} | event_present=None tei_present=None status=None sync_error=None |

Evidence: verdict.json in this folder; evidence jsons/txts + screenshots in evidence/; full UI dumps/screenshots in the workflow artifact linked from the run.
