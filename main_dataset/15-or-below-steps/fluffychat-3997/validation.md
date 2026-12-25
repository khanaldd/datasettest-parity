# Validation — PROVEN

- Case: fluffychat-3997
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51794435344
- Counts: buggy wrong 3/3, fixed right 3/3, website right, second route wrong.
- Bug: forwarding a thread reply to the same room keeps the m.thread relation. Buggy FluffyChat v2.11.6 forwarded copy: m_relates_to=m.thread; fixed v2.12.0 and Element Web: m_relates_to absent. http:// homeserver entry accepted.
- Verified steps: 15 agent actions incl. login on the buggy journey: Sign in, type homeserver, tap homeserver entry, Continue, type username, type password, Login, Continue (crypto identity), tap room, tap thread/replies, long-press thread reply, Forward, tap room in forward dialog, Forward/Send, Forward confirm. Field tap+type counted as one typing action; repeat-arm unverified-banner dismiss excluded from floor. Exactly 15, so 15-or-below band and 10-or-above.
- Explore determinism: buggy wrong in fulls 51748688385/51754717081/51762280313/51767111659/51770566711/51777617494/51783792859/51789229919 (app 3/3+3/3+second wrong in the later ones; website arm harness-failed there on Element Web identity/rate-limit flow, fixed via Can't-confirm/Continue/password handling and Synapse rc_login limits); website right standalone 51744302646, 51776689232, 51782646492 and in this full run.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"m_relates_to": null} | {"m_relates_to": "m.thread"} |
| buggy-2 | {"m_relates_to": null} | {"m_relates_to": "m.thread"} |
| buggy-3 | {"m_relates_to": null} | {"m_relates_to": "m.thread"} |
| fixed-1 | {"m_relates_to": null} | {"m_relates_to": "absent"} |
| fixed-2 | {"m_relates_to": null} | {"m_relates_to": "absent"} |
| fixed-3 | {"m_relates_to": null} | {"m_relates_to": "absent"} |
| second-route | {"m_relates_to": null} | {"m_relates_to": "m.thread"} |
| website | {"m_relates_to": null} | {"m_relates_to": "absent"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run. APKs exceed 100 MB and are stored as 64 MiB parts with reassembly README in apk/.
