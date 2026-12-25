# Validation — NOT_PROVEN

- Case: mealie-54
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51800423333
- Counts: {"buggy_wrong": "0/3 explore (no server entry)", "fixed_right": "not run", "website_right": true}

| run | before (API) | after (API) |
|---|---|---|
| explore-buggy-51788812828 | {"recipe_scale": null, "recipe_servings": 4.0} | {"recipe_scale": null, "recipe_servings": 4.0} |
| explore-buggy-51791353572 | {"recipe_scale": null, "recipe_servings": 4.0} | {"recipe_scale": null, "recipe_servings": 4.0} |
| explore-buggy-51800423333 | {"recipe_scale": null, "recipe_servings": 4.0} | {"recipe_scale": null, "recipe_servings": 4.0} |

Website right run 51751159962 recipe_scale=2.0 servings=4.0. Buggy app journey completed UI (servings 4->8 screenshot, Add to meal plan dialog, Save) in 3 explores but no mealplan entry reached server (docker log: no POST /api/households/mealplans), so wrong-scale data never observed; fixed/second-route not run. Steps claimed 16-18 incl login, not verified.

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
