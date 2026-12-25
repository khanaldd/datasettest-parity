# AUDIT — tasks-1672 (Z merge 2026-12-22, screening only, NOT PROVEN)
- Verdict: HOLD-A confirmed. Source staging-Z1.
- Verbatim: body ~250w (claim 249w) with server VTODO evidence.
- Recount: pack 24; discounting optional description/due/priority enrichment core (create tag, task+tag, rename tag, second task+renamed tag) ~17, floor >=12.
- Fix/wrong-data: commit 22a8f3a (2026-06-26) linked; existing task CATEGORIES stays old tag server-side, new task gets new name.
- Blockers: NC Tasks web global tag rename not established (REJECT if web cannot, no waiver); first-fixed release + buggy pre-fix pair x86_64/signer unverified; DAVx5 pin/cleartext owed; report server radicale vs NC website arm — bug must reproduce on NC CalDAV, pins owed.
- Cap/dedupe: Tasks.org ready tasks-719 1/3 (636/3023/3247 REJECT); +1672+3011 = 3/3 FULL. Distinct cause vs 3011 (rename vs new-tag-no-description).
- Port: 9702 unique, no renumber. Compose valid, env passwords. NOT-YET-RUN.

- AA merge 2026-12-22: AA1 REJECT: NC Tasks web no global tag rename (per-task CATEGORIES only through 0.18.1), oracle fails no waiver. Tasks cap frees. Screening only NOT PROVEN.
