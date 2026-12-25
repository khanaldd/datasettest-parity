# Validation — NOT PROVEN (website oracle invalid)

- Case: dhis2-77368
- Status: NOT_PROVEN. No locked buggy x3 / fixed x3 / website / second-route verdict exists; the website oracle could not be made valid, so no API-oracle substitution was used and the case is not counted as proved.
- Bug shape attempted: DHIS2 Android Capture 3.4.2 ignores SETMANDATORYFIELD on data element Y when Y also carries a HIDEOPTION rule action, so an event can complete/sync COMPLETED with Y absent; fixed 3.5.1 and the website should block completion until Y=Alpha is filled (goal: X=No, T/U/V/W/A1/A2 specified, fill Y only if blocked as mandatory).
- Website oracle invalid, evidence:
  - Web Capture on DHIS2 2.42.4: selecting the Alpha chip (run 51735288685) and the Beta chip (run 51733408479) for Y never committed to form state — Y requiredError / "This field is required" persisted and Complete stayed blocked with nothing saved, under both seed variant A (HIDEOPTION Y/Gamma inside both branch rules) and variant B (HIDEOPTION moved to always-on rule Par77368R03, SETMANDATORYFIELD rule Par77368R02 with no option action).
  - Web Capture on DHIS2 2.42.7.1: the Y input is absent from the form, so the same task cannot be performed / Y=ALPHA cannot be saved there.
  - Tracker Capture (dhis-web-tracker-capture) on DHIS2 2.41: Y renders with `ng-hide` + `ng-invalid-required` (hidden yet required-invalid), so Y cannot be filled and the form cannot complete validly there either.
  - Website-oracle attempt runs: 51733408479, 51735288685, 51738117707, 51742881628, 51756542129 (https://github.com/khanaldd/datasettest-parity/actions/runs/<id>).
- Therefore there is no identical-seed website arm that saves the right data (COMPLETED, Y=ALPHA); the wrong-vs-right diff cannot be established on this shape. NOT PROVEN, oracle-invalid.
- Steps: ~20 full-agent claimed in the pack (incl. login), not verified (no locked run completed).
- APK pair (not proven): buggy 3.4.2 dhis2-v3.4.2.apk 129,432,553 B; fixed 3.5.1 dhis2-v3.5.1.apk 106,114,163 B. See apk-before.txt / apk-after.txt.
- Server/seed: docker/compose.yml + docker/dhis.conf + docker/seed.md (fixed-UID Par77368* metadata, seed variant B).
