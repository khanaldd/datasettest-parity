# Validation — PROVEN

- Case: docspell-31
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51754209832
- Counts: buggy wrong 3/3, fixed right 3/3, website right, second route wrong.
- Bug: sharing a PDF to Docspell Share saves the server item with a document-id-derived name instead of the filename. Buggy v0.4.0: item_name_kind=document-id-derived; fixed v0.8.0 and Docspell web upload: item_name_kind=filename. Server Docspell v0.34.0.
- Verified steps: 8 agent actions incl. target config (no user/password login in app; target URL/source config is the login-equivalent setup): tap add-target FAB, type target name, type target URL, tap ADD, tap Download in Files, long-press PDF, tap Share, tap Docspell Share (single target uploads directly). Field tap+type counted as one typing action. Nominal 11–13 overcounted; honest recount is 8, so 15-or-below band and not 10-or-above.
- Explore determinism: buggy wrong in explore 51739140652 and full 51742745886 (app 3/3+3/3, website arm harness-failed there); website right in this full run after file-chooser/Submit fix and longer joex processing poll.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"item_name_kind": null} | {"item_name_kind": "document-id-derived"} |
| buggy-2 | {"item_name_kind": null} | {"item_name_kind": "document-id-derived"} |
| buggy-3 | {"item_name_kind": null} | {"item_name_kind": "document-id-derived"} |
| fixed-1 | {"item_name_kind": null} | {"item_name_kind": "filename"} |
| fixed-2 | {"item_name_kind": null} | {"item_name_kind": "filename"} |
| fixed-3 | {"item_name_kind": null} | {"item_name_kind": "filename"} |
| second-route | {"item_name_kind": null} | {"item_name_kind": "document-id-derived"} |
| website | {"item_name_kind": null} | {"item_name_kind": "filename"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
