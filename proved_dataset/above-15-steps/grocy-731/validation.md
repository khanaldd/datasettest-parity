# Validation — PROVEN

- Case: grocy-731
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51471783259
- Date (UTC): 2026-12-24T01:23:39.407396+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Default"}}
- Claimed honest steps: 15
- Verified honest steps (locked journey actually executed, post-sign-in; sign-in/setup/seeding/readback/scroll/repeats/optional excluded): 21
- Tier A verified 21 steps (above-15 band). Claimed pack count 15 collapsed location/unit subpage pickers; locked journey enumeration above counts each genuine tap.
## Verified journey enumeration
1. Tap Shopping list
2. Tap New entry
3. Tap shopping-list selector
4. Tap Weekend
5. Tap product field
6. Type "Parity Oats 731"
7. Tap cloud/continue
8. Tap "Create new product and use input as name" (BUG STEP)
9. Tap Proceed
10. Tap Default location section
11. Tap None selected (location field)
12. Tap Pantry
13. Back to product form
14. Tap Quantity unit section
15. Tap None selected (unit field)
16. Tap Piece
17. Back to product form
18. Tap cloud to save product
19. Tap amount field
20. Type 2
21. Tap cloud to save entry
Second route: product name typed before list selection; result wrong again (Default list).

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Default"} |
| buggy-2 | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Default"} |
| buggy-3 | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Default"} |
| fixed-1 | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Weekend"} |
| fixed-2 | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Weekend"} |
| fixed-3 | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Weekend"} |
| second-route | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Default"} |
| website | {"product": "Parity Oats 731", "amount": null, "shopping_list": null} | {"product": "Parity Oats 731", "amount": 2, "shopping_list": "Weekend"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
