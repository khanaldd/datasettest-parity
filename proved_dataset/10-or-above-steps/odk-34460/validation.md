# Validation — PROVEN

- Case: odk-34460
- Locked full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51750194127
- Artifact: evidence-odk-34460-full-51750194127 (id 17836950993)
- Verified steps (main journey, incl. Collect manual token-URL setup,
  form download, navigation): 25. Second route (draft save/reopen): 30.
- Task: fill group1 (Monitoring, Distribution point, staff 3,
  beneficiaries 0, Under 30 minutes, complaint Yes), leave the eight
  group2 ratings to the dynamic default
  if(once(${beneficiaries}=0),'no_info',null) with trigger
  ${beneficiaries}, finalize and send. Ratings are optional in the
  fixture form (disclosed) so a missing default submits blank instead
  of blocking on required validation.

| run | after (Central submission XML ratings) |
|---|---|
| buggy-1 | [null x8] |
| buggy-2 | [null x8] |
| buggy-3 | [null x8] |
| fixed-1 | [no_info x8] |
| fixed-2 | [no_info x8] |
| fixed-3 | [no_info x8] |
| second-route (draft reopen, buggy) | [null x8] |
| website (Enketo public link) | [no_info x8] |

Counts: buggy_wrong 3/3, fixed_right 3/3, website_right true,
second route also wrong => PROVEN.

Explore evidence before locking: manual change to "good" saved "good"
in buggy (all-trigger, field-list and non-field-list; draft reopen
also good); trigger-only-first-rating form saved good+no_info x7 in
BOTH buggy and fixed (plain-calculation overwrite, not the fix);
beneficiaries standalone preloaded and saved good in buggy. The
discriminating reported symptom is EvansO/ahblake: dynamic default
not set across groups in buggy, set when triggered in fixed/Enketo.
Daria_Gordina overwrite-on-submit was not reproduced in any variant.
