# dhis2-77368 — NOT PROVEN (website oracle invalid)

NOT PROVEN: web Capture 2.42.4 Alpha/Beta chip requiredError persists (variant A+B), 2.42.7.1 Y absent, Tracker Capture 2.41 Y ng-hide ng-invalid-required. Runs 51733408479, 51735288685, 51738117707, 51742881628, 51756542129. See validation.md. Original screening/harness notes below.

# dhis2-77368 — HIDEFIELD/mandatory rule ignored when DE also has HIDEOPTION action; value cleared (HOLD-A, screening only, NOT PROVEN)
- Report: https://community.dhis2.org/t/77368 (2026-10-09, Matthew_Boddie, genuine user, verbatim in bug-report.txt). Buggy 3.4.2/3.4.1/3.3.1; web Capture correct per reporter; 2.8.2/2.9.1 correct.
- Root cause/fix (app): team post #8: option-action refresh change introduced 3.1.0.1, fixed 3.5.1; commit 4305ef989 2026-11-02 "fix: [ANDROAPP-7937] Keep HIDEFIELD and other rule effects on fields with option rule actions (#5297)", in tag 3.5.1.
- Wrong server-saved shape GATE (why HOLD not READY): when trigger X=Yes, DE Y should hide but stays visible and its selected value is removed each time; when X=No, Y should be mandatory but saving without Y is allowed. Parity neutral-goal risk: if goal specifies entering Y under X=No, buggy app stores it ("When not DE X, the value is stored"); if X=Yes, website hides Y so saved-empty matches buggy. Wrong-vs-right server diff only via mandatory-not-enforced omission path, which a specified-answer goal may not exercise. Parent ruling needed on goal shape before READY.
- Pair (official GitHub APKs, NOT downloaded): buggy 3.4.2 dhis2-v3.4.2.apk 129432553B -> fixed 3.5.1 dhis2-v3.5.1.apk 106114163B. Cleartext exact: usesCleartextTraffic=true at both tags (manifest checked). x86_64/signer verify at download.
- Docker: dhis2/core era tag exists (2.42.4.1/2.42.5/2.43.0 checked on Docker Hub) + postgres; pin digest at seed. Port 127.0.0.1:9850 reserved. Seed tracker program: boolean X, option-set Y with HIDEOPTION action + HIDEFIELD/MANDATORYFIELD rules, DEs P/Q/R/S.
- Website same task: DHIS2 web Capture app, same tracker event form; reporter states not happening on Capture.
- Check: GET /api/tracker/events/{id} dataValues for Y.
- Cap DHIS2 0/3 ready (this + 2 AC3 holds tracked). Dedupe: not in merged 177 (odk-7126 distinct).
- Honest actions ~14: open program, select org unit, search/open TEI, open enrollment, add/open event stage, answer X, answer Y, answer P,Q,R,S (4), answer 2 further DEs, save/complete, sync. Multi-field tracker form genuine, no padding; exact count depends on seeded stage layout - recount at seed.
- NOT reproduced/proven. Screening only.
## Neutral goal
Complete the seeded tracker event form with the specified answers and save/sync it.
## Saved data
Buggy: Y value cleared / mandatory Y omittable. Correct (fixed+website): rule effects applied, Y stored when required.

## Harness addendum (local prep, NOT RUN, NOT PROVEN)
Parent-directed top-down ~20 prove attempt. Goal-shape resolved as
conditional specified-answer: X=No + T/U/V/W/A1/A2 specified, complete
without Y, fill Y=Alpha only if blocked as mandatory. Buggy saves
COMPLETED/Y absent; fixed+website block then save Y=ALPHA. Website arm
first as kill-check. See docker/seed.md + case.json. Screening HOLD-A
label above stands until locked runs prove otherwise.

Seed variant B ACTIVE: with HIDEOPTION Y/Gamma inside both branch
rules, website Y chips never committed (Beta CI 51733408479, Alpha
CI 51735288685: chip present, Y still "This field is required",
Complete blocked, nothing saved). HIDEOPTION Y/Gamma now sits alone
in always-on rule Par77368R03 (condition `true`, priority 3);
Par77368R01 (`#{X77368}`) = HIDEFIELD Y + SETMANDATORYFIELD P/Q/R/S,
Par77368R02 (`!#{X77368}`) = SETMANDATORYFIELD Y + HIDEFIELD
P/Q/R/S with no option action, and DE Y still carries a HIDEOPTION
action from R03, so the bug trigger is kept. Shared seed:
website_dhis277368.py imports seed() from prove_dhis277368.py.
