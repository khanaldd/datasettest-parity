# nextcloud-deck-1720 — Checkbox tick in view mode not persisted to card markdown
> Status update (AU5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.
- Status: HOLD (named blockers only). NOT YET RUN. Screening only.
- Issue: https://github.com/stefan-niedermann/nextcloud-deck/issues/1720 opened 2025-01-11, closed 2025-01-12.
- Report: ~120 words incl. template (below 150 preference — flagged; bug statement itself is precise with exact markdown values).
- Before: Deck Android 1.24.3 (reported). Server: Nextcloud 29.0.10, Deck server 1.13.3, Nextcloud Android 3.30.7 (all reported exact).
- Fix: 1.24.5 changelog "Fix Checkbox state is not persisted after Update" (shipped 2025-01-12 per Play history; some secondary sources misdate it 2026-02-26 — verify). First-fixed = 1.24.5 unless 1.24.4 exists with fix (verify; archive shows 1.24.3 then 1.24.5).
- Blockers: short report; Files-app SSO second-app chain; cleartext http://10.0.2.2 not source-verified; x86_64 of exact 1.24.3/1.24.5 F-Droid assets unverified; Docker tag nextcloud:29.0.10-apache unverified; whether view-mode tick auto-saves or needs explicit save must be confirmed on device (deterministic either way, no sync timing if save is explicit/awaited).
- Deck cap: 644 + 1887 + this = 3/3.
- Action count: 15 (medium). Seed (not counted): board/list/card with 3-item checklist description, all unchecked.

## Neutral goal (no failure hint)
On board "Parity Board 1720", open card "Parity Card 1720" in list "To do". In the card description checklist, tick "Buy milk" and "Buy eggs", leave "Buy bread" unticked, set due date 2027-01-15, add label "parity", and save.

## App steps (one per line, from first screen after sign-in)
1. Tap board "Parity Board 1720"
2. Tap card "Parity Card 1720"
3. Tap description / view-mode area
4. Tap checkbox "Buy milk"  <-- BUG STEP (tick not written to markdown)
5. Tap checkbox "Buy eggs"  <-- BUG STEP
6. Tap due-date row
7. Pick 2027-01-15
8. Tap confirm/OK
9. Tap labels row
10. Tap label "parity"
11. Tap back/close labels
12. Tap save
13. Tap back to board
14. Tap card again to reopen
15. Tap description to view checklist

## Website steps (same task, roughly same order)
1. Open Deck board "Parity Board 1720"
2. Open card "Parity Card 1720"
3. Tick "Buy milk" and "Buy eggs" in description checklist, leave "Buy bread"
4. Set due date 2027-01-15
5. Add label "parity"
6. Close/save card

## Saved data
Buggy app: card description markdown still "- [ ] Buy milk" / "- [ ] Buy eggs". Fixed app and website: "- [x] Buy milk", "- [x] Buy eggs", "- [ ] Buy bread". Check via Deck REST API GET card description.
