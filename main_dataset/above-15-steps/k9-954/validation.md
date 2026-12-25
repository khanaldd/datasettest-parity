# Validation — PROVEN

- Case: k9-954
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51741091874
- Counts: buggy wrong 3/3, fixed right 3/3, website right, second route wrong (attachment absent, size collapses).
- Bug: editing an externally created draft larger than 128 KiB in K-9 Mail loses the attachment on save. Buggy 24.0 saves draft with attachment absent (RFC822.SIZE collapses to ~947 bytes); fixed 25.0 and Roundcube website keep attachment present (~164.6 KB).
- Verified steps: 31 agent actions incl. login/server config on the buggy journey (32 incl. the scroll to reveal Next; field tap+type counted as one typing action): Get started, Add an email account, type email, Next, Configure manually, IMAP security dropdown, None, type password, type server, type port, type username, Next, SMTP security dropdown, None, type password, type server, type port, type username, Next, special-folders Next, type display name, Next, sync-options Next, drawer, Drafts, Load up to 100 more, open draft, type subject, type body, More options, Save as draft. Above-15 either way; nominal 11–13 assumed standard login, actual manual IMAP+SMTP config is longer.
- Explore determinism: buggy wrong in explore 51736277846; website right in 51736230217 and in full run.

| run | before (IMAP) | after (IMAP) |
|---|---|---|
| buggy-1 | {"attachment": "present"} | {"attachment": "absent, size collapses"} |
| buggy-2 | {"attachment": "present"} | {"attachment": "absent, size collapses"} |
| buggy-3 | {"attachment": "present"} | {"attachment": "absent, size collapses"} |
| fixed-1 | {"attachment": "present"} | {"attachment": "present"} |
| fixed-2 | {"attachment": "present"} | {"attachment": "present"} |
| fixed-3 | {"attachment": "present"} | {"attachment": "present"} |
| second-route | {"attachment": "present"} | {"attachment": "absent, size collapses"} |
| website | {"attachment": "present"} | {"attachment": "present"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
