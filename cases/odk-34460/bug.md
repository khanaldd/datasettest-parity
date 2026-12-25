# odk-34460 — Group-triggered dynamic default overrides user choice on submit (HOLD-A, screening only, NOT PROVEN)
- Report: https://forum.getodk.org/t/triggers-not-working-on-groups-on-odk-collect/34460 post#1 EvansO 2021-07-26 (210w verbatim) + post#6 Daria_Gordina 2021-12-29 (133w, overriding-choice symptom) + post#7/#9 confirmation; all in bug-report.txt. Genuine users, Enketo correct, Collect wrong.
- Symptom: beneficiaries observed=0 pre-loads rating "no_info" via calculation+trigger across groups; user changes to "good", submits, downloaded server data shows "no_info".
- Fix (app): JavaRosa PR getodk/javarosa#671 "Allow fields in group to trigger action outside", listed in ODK Collect v2022.3.0 release notes (2022-08-01); forum team post#8 fix in v2022.3 beta, user post#9 confirms changed default not recalculated on submit.
- Pair (official GitHub APKs, NOT downloaded): buggy v2022.2.3 ODK-Collect-v2022.2.3.apk 13497201B -> fixed v2022.3.0 ODK-Collect-v2022.3.0.apk 17005219B. Cleartext exact at both tags: usesCleartextTraffic=true + network_security_config cleartextTrafficPermitted=true. x86_64/signer verify at download (universal APK expected).
- HOLD gate (single): ODK Central local-http route unproven. Central compose is nginx SSL-terminating (DOMAIN/SSL_TYPE, service:8383 internal, Enketo internal); proving needs a compose override mapping service directly to 127.0.0.1:9915 for Collect OpenRosa http://10.0.2.2:9915 plus Enketo web-form route, or parent ruling on self-signed https. Do not promote READY until that route is evidenced on paper (config) — no waiver granted.
- Website same task: Enketo web form of same XLSForm (reporter: works on Enketo), same field order.
- Docker: getodk/central compose era ~v1.5/2022 (closest contemporary, state at seed; pin digests then). Seed XLSForm mirroring reported testaleppo structure (survey sheet inspected: group1 general-info fields, group2 eight rating select_one fields with if(once(beneficiaries=0),'no_info',null) calculations, one with explicit trigger) — simplified choices, no reporter data/choices copied.
- Check: Central submissions OData/REST for rating fields (e.g. BSFP_Distribution / Entitlements_knowledge_by_beneficiaries): buggy "no_info", fixed+web "good".
- Actions ~15 field-level (tier A, no padding): open form, type-of-visit select, distribution-site select, staff count type, beneficiaries type 0, waiting-duration select, complaint-mechanism select, 8 rating selects changed no_info->good, finalize/send. Swipe/next taps extra, not counted. All fields are in reported form; optional text fields excluded.
- Cap ODK: odk-7126 already REJECT in merged pool, so 0 ready / this 1 tracked. Dedupe: distinct cause from odk-7126 (range rotation) and DHIS2 holds.
- NOT reproduced/proven. Screening only; nothing downloaded (APK), run, posted, pushed.
## Neutral goal
Fill the distribution monitoring form: visit type, site type, 3 staff, 0 beneficiaries observed, waiting duration and complaint mechanism as specified, rate all eight distribution aspects "good", finalize and send.
## Saved data
Buggy: ratings saved "no_info" despite "good" selected. Correct (fixed+Enketo): ratings saved "good".

## Proof outcome (2026-12-25)
PROVEN, verified 25 steps, run 51750194127: buggy v2022.2.3 saved
blank ratings x8 (3/3 + draft-reopen second route), fixed v2022.3.0
and Enketo saved no_info x8. Neutral goal as proven: fill general
information with 0 beneficiaries, leave ratings to the dynamic
default, finalize/send. Manual-change-to-good and overwrite variants
did not discriminate (see validation.md).
