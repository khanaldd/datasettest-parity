# Validation — PROVEN

- Case: element-1506
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51770557788
- Counts: buggy wrong 3/3, fixed right 3/3, website right, second route wrong.
- Bug: mentioning paritybot with markdown ON saves the plain-text body as a markdown link. Buggy Element Android v1.0.9 body: `[paritybot](https://matrix.to/#/@paritybot:parity.local): parity hello`; fixed v1.0.10 and Element Web body: `paritybot: parity hello`. Markdown ON in both app arms (fresh install defaults OFF, enabled in Settings > Preferences).
- Verified steps: 22 agent actions incl. login on the buggy journey: Sign in (splash), Other/custom server, type homeserver, Continue, Sign In, type username, type password, tap Login, Skip verification, drawer, Settings, Preferences, toggle Markdown formatting on, Back, Back, tap room, tap composer, type @par, tap paritybot suggestion, backspace trailing space, type ": parity hello", tap Send. Field tap+type counted as one typing action; room scroll and repeat verify-skips excluded. Nominal 11–13 undercounted login+markdown setup.
- Explore determinism: buggy wrong in explore 51739079449; app 3/3+3/3+second wrong also in fulls 51753737729/51759078422/51764380792 (website arm harness-failed there on verification-dialog Skip); website right standalone 51738329436 and 51769587712 and in this full run.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"body": null} | {"body": "[paritybot](https://matrix.to/#/@paritybot:parity.local): parity hello"} |
| buggy-2 | {"body": null} | {"body": "[paritybot](https://matrix.to/#/@paritybot:parity.local): parity hello"} |
| buggy-3 | {"body": null} | {"body": "[paritybot](https://matrix.to/#/@paritybot:parity.local): parity hello"} |
| fixed-1 | {"body": null} | {"body": "paritybot: parity hello"} |
| fixed-2 | {"body": null} | {"body": "paritybot: parity hello"} |
| fixed-3 | {"body": null} | {"body": "paritybot: parity hello"} |
| second-route | {"body": null} | {"body": "[paritybot](https://matrix.to/#/@paritybot:parity.local): parity hello"} |
| website | {"body": null} | {"body": "paritybot: parity hello"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
