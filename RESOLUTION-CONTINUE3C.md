# RESOLUTION-CONTINUE3C

Attempted despite cap/shape/label per Samarg direction. Steps incl login.

## avocook-129 — PROVEN (15 steps incl login)
- Run https://github.com/khanaldd/datasettest-parity/actions/runs/51750221600
- Buggy 5.0.0 wrong 3/3 {"second_ingredient": false, "second_line": false}; fixed 5.0.1 right 3/3 both true; website Cookbook right; second route wrong.
- Folders: proved_dataset/15-or-below-steps/avocook-129, main_dataset/15-or-below-steps/avocook-129, proved_dataset/10-or-above-steps/avocook-129 (APKs split parts in apk/)

## etar-1686 — PROVEN (27 steps incl DAVx5 login)
- Run https://github.com/khanaldd/datasettest-parity/actions/runs/51757114764
- Buggy 1.0.46 wrong 3/3 {"calendar_preserved": false}; fixed 1.0.47 right 3/3 true; website Calendar right (no offline calendar on web, shape labelled); second route wrong.
- Note: app recurrence weekly in harness (yearly spinner unselectable); change-all dialog + selector bug identical. Issue reported yearly all-day.
- Folders: proved_dataset/above-15-steps/etar-1686, main_dataset/above-15-steps/etar-1686, proved_dataset/10-or-above-steps/etar-1686 (APKs in apk/)

## jtx-blank-collection — NOT_PROVEN
- Buggy 2.17.03 right on Local->dst (51737754388) and Local->src->dst (51741932638): {"blank_entries": 0, "titled_in_dst": 1}; website right (51748507074).
- Blank entry is local-only; no blank VTODO syncs. Folder: not_proven/jtx-blank-collection
