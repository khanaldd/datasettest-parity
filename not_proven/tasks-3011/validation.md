# Validation — NOT_PROVEN

- Case: tasks-3011
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51758609870
- Counts: {"buggy_wrong": "0/3", "fixed_right": "3/3", "website_right": true}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"task1_categories": null, "task2_categories": null} | {"task1_categories": "paritytag", "task2_categories": "paritytagtwo"} |
| buggy-2 | {"task1_categories": null, "task2_categories": null} | {"task1_categories": "paritytag", "task2_categories": "paritytagtwo"} |
| buggy-3 | {"task1_categories": null, "task2_categories": null} | {"task1_categories": "paritytag", "task2_categories": "paritytagtwo"} |
| fixed-1 | {"task1_categories": null, "task2_categories": null} | {"task1_categories": "paritytag", "task2_categories": "paritytagtwo"} |
| fixed-2 | {"task1_categories": null, "task2_categories": null} | {"task1_categories": "paritytag", "task2_categories": "paritytagtwo"} |
| fixed-3 | {"task1_categories": null, "task2_categories": null} | {"task1_categories": "paritytag", "task2_categories": "paritytagtwo"} |

Website right run 51734206605. One explore (51756082301) showed wrong shape, but locked full buggy 15.7.2 saved right CATEGORIES 3/3; create-with-tag also right (51746638013). Second-route arm harness-failed in full run; verdict rests on buggy right 3/3. Steps claimed 16-19 incl DAVx5 login, not verified.

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
