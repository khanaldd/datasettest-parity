# Audit verdict — readyou-398

- Verdict: **REJECT** (screening only, NOT PROVEN, nothing run)
- Honest report words: 377 (substantive; 0 = verbatim not retrieved)
- Honest post-sign-in actions: 7 (below-12)
- Assigned host port: 12507 (127.0.0.1 only; emulator http://10.0.2.2:12507)
- Best pack copied from: `parity-new-bugs-staging-B/readyou-398`
- Reason: core ~7, rest verification padding

- G4 2026-12-22: dispute settled, core 7 correct, no genuine 12+ path; REJECT stands (see bug.md).

## Resolution M1 tier-B (2026-12-22, screening only, NOT PROVEN, nothing downloaded/run)
- Verdict: **READY-B** (tier B sub-12 authorized; tier A 12+ unchanged). Supersedes G4 REJECT,
  whose sole blocker was honest actions 7 (<12). All other gates verified in pack (see
  ../RESOLUTION-M1-tierB.md): verbatim 377w, PR #399, 0.9.7->0.9.8 official universal pair +
  cleartext source-verified both tags, Miniflux 2.0.44 + aux exact Docker, website mark-all
  correct, wrong saved unread status API-checkable, cap ReadYou 1/3.
- Honest goal/actions for prove: category, feed, Unread filter, mark menu, Mark All as Read
  (bug step) + <=2 navigation =7. Steps 7-13 above are verification/repeat padding, superseded
  as goal text (refresh/sync + API readback still done as prove procedure, not counted).
  Prove gates: signer/SHA/native libs at approved download, Fever endpoint form, device recount,
  buggy A/B/C unread 3/3, fixed+website all read.
