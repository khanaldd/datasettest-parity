# dhis2-77368 seed / harness design (LOCAL PREP ONLY, NOT RUN, NOT PROVEN)

Server: `dhis2/core:2.42.4` + `ghcr.io/baosystems/postgis:16-3.5`,
empty DB, port 127.0.0.1:9850, `dhis.conf` mounted at
`/opt/dhis2/dhis.conf`. Empty-DB default login admin/district
(disposable). Pin image digests after first pull.

Seed is in `harness/prove_dhis277368.py` (`seed()`), shared by the
website arm. Fixed UIDs throughout (`Par77368*`, 11 chars) so the
check needs no ID discovery:

- Org unit ParityOrg77368; admin assigned capture/data-view/TEI-search
  org unit BEFORE the TEI seed, verified via `/api/me` all three lists
  (PUT full user, JSON-Patch fallback, cookie session dropped for a
  fresh principal; sibling dhis2-58142 pattern). CI 51720082279:
  unverified PUT 200 yet TEI 409 E1000 no-write-access / verify 403
  E1006; else also Android syncs no program.
- Option set Alpha/Beta/Gamma; DEs X (BOOLEAN), Y (TEXT+option set),
  P/Q/R/S + T/U/V/W/A1/A2 (TEXT), all `compulsory=false` in the stage
  (mandatory must come from the rule, not the stage flag).
- TE type ParityPerson77368 + attribute ParityName77368; tracker
  program Parity77368 (WITH_REGISTRATION, org unit assigned, default
  categoryCombo fetched and used if present); repeatable stage
  ParityStage77368 with all 12 DEs.
- Rule variable X77368 (DATAELEMENT_CURRENT_EVENT on X); rules
  (seed variant B ACTIVE, see below):
  `Par77368R01` priority 1, `#{X77368}` -> HIDEFIELD Y,
  SETMANDATORYFIELD P/Q/R/S;
  `Par77368R02` priority 2, `!#{X77368}` -> SETMANDATORYFIELD Y,
  HIDEFIELD P/Q/R/S (no option action in this rule);
  `Par77368R03` priority 3, `true` (always-on) -> HIDEOPTION
  Y/Gamma (the only HIDEOPTION action; DE Y still carries it, so
  the bug trigger is kept).
  (Action type is SETMANDATORYFIELD; pack shorthand MANDATORYFIELD.)
- TEI "Parity Person 77368" + ACTIVE enrollment via `POST /api/tracker`.
- Between arms: prior events deleted via tracker importStrategy=DELETE;
  fresh APK install each arm.

## Goal-shape (why this can diff, and when it honestly cannot)

Specified answers: X=No, T/U/V/W/A1/A2 fixed values; complete+sync;
fill Y=Alpha ONLY if completion is blocked for a mandatory field.
Buggy 3.4.2 ignores SETMANDATORYFIELD on Y (HIDEOPTION trigger), so
it completes and syncs COMPLETED with Y absent. Fixed 3.5.1 and web
Capture block, agent fills Alpha, COMPLETED with Y=ALPHA.
Specifying Y up front would store it on buggy too (reporter), and the
X=Yes hide branch saves Y-empty on both sides, so neither diffs.
Second route = same task, fields first and X=No last (buggy).

Kill conditions (report NOT_PROVEN / no valid diff, do not reshape
silently): website saves completed without Y; DHIS2 server tracker
import rejects buggy's completed-without-Y sync; buggy 3.4.2 does not
reproduce under variant B below.

Seed variant B ACTIVE (explicit change after website evidence, not a
silent tweak): with HIDEOPTION Y/Gamma inside both branch rules, the
website arm's Y chip never committed to form state -- Beta chip
(CI 51733408479) and Alpha chip (CI 51735288685) both left Y
"This field is required" and Complete blocked with nothing saved.
HIDEOPTION Y/Gamma therefore moved out of both branch rules into
separate always-on rule `Par77368R03` (condition `true`, priority 3),
so the SETMANDATORYFIELD Y rule `Par77368R02` has no option action;
branch rules stay reporter-shaped otherwise, and DE Y still carries
a HIDEOPTION action (from R03), keeping the bug trigger. Condition
`true` (always performed, per DHIS2 program-rule docs for web +
Android) was chosen over `d2:hasValue('X77368')` so the hide does
not depend on hasValue semantics for boolean false in the X=No
branch. Surviving actions keep their UIDs; the duplicate branch
HIDEOPTION (old `Par77368A06`) is dropped, which assumes the
documented empty DB (re-seeding over a variant-A DB would leave A06
on R01). The seed is shared: `website_dhis277368.py` imports
`seed()` from `prove_dhis277368.py`, so both arms get variant B.

## Run order

1. `mode=website` FIRST (kill-check oracle + seed/boot validation;
   no emulator needed).
2. `mode=explore` (buggy) for Android labels/sync timing, then
   `explore-fixed` if needed.
3. `mode=full` only after 1+2 pass: buggy x3, fixed x3, second-route,
   verdict.py compares after-state to case.json wrong/right.

Known risks: DHIS2 first boot minutes + heavy with emulator on one
runner (heap capped 1536m); first Android metadata sync slow (login
wait 10 min); default categoryCombo may not exist on empty DB (seed
omits it then and gates on import verification); Android boolean /
option / complete-dialog labels unverified until explore; web Capture
selectors unverified until website run (launch URL via /api/apps).
