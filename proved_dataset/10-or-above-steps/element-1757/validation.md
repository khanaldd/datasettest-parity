# Validation — PROVEN

- Case: element-1757
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51356312125
- Date (UTC): 2026-12-23T14:58:20.447334+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"formatted_body_suffix": "blubb blibli <3 testo"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli <3 testo"} |
| buggy-2 | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli <3 testo"} |
| buggy-3 | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli <3 testo"} |
| fixed-1 | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli &lt;3 testo"} |
| fixed-2 | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli &lt;3 testo"} |
| fixed-3 | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli &lt;3 testo"} |
| second-route | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli <3 testo"} |
| website | {"formatted_body_suffix": null} | {"formatted_body_suffix": "blubb blibli &lt;3 testo"} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
