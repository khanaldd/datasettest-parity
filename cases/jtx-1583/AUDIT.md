# AUDIT — jtx-1583 (Z merge 2026-12-22, screening only, NOT PROVEN)
- Verdict: HOLD-A confirmed (not READY, not proven). Source staging-Z1.
- Verbatim: bug-report.txt present, body ~180w (pack claim 179w; header excluded). User report, clear scenario.
- Recount: pack 30 nominal includes optional description/priority/category enrichment; discounted core (parent title, child title+link, duplicate, edit copy description+due) still ~18 post-sign-in actions, floor >=12 established. Login/setup/sync/readback excluded.
- Fix/wrong-data: commit f8e7dd5 / milestone 2.10.1 linked; duplicated child VTODO RELATED-TO absent server-side = API-visible wrong data.
- Blockers (unchanged): NC Tasks web duplicate+parent-preservation equivalence unverified (REJECT if no web duplicate, no waiver); exact .ose buggy/fixed pair x86_64/signer/size unverified; DAVx5 companion pin + exact-tag cleartext owed; NC/Tasks era pin unverified.
- Cap/dedupe: jtx READY jtx-1815 1/3; +1583+1366 = 3/3 FULL tracked. Slug/cause new vs merged (1815 move, 2205/blank REJECT).
- Port: 12503 unique vs merged (max 9633), no renumber. Compose YAML valid, passwords env-only. Files complete; check.json/validation NOT-YET-RUN.

- AA merge 2026-12-22: AA1 PROMOTE READY-A: archive pair 2.09.01.ose->2.10.01.ose exists, DAVx5 4.4.3.2-ose cleartext prior exact, oracle pin NC31.0.4+Tasks0.18.1 (duplicate only from Tasks0.18.0); HARD prove gate web duplicate preserves RELATED-TO else demote/reject. Size/sha/ABI/signer + NC docker tag at download/seed. Screening only NOT PROVEN.
