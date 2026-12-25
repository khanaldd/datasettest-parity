# Seed (draft, not run)
Made-up test accounts only. No passwords/tokens in files beyond local-only placeholders.
1. Install/enable Deck server app (version pinning = blocker).
2. Create test user; via Deck API create board with stacks A and B.
3. App journey per ../bug.md (11 actions, TZ=UTC, due 14:30 set in edit, then move A->B).
4. Readback card duedate via Deck API; compare buggy 00:00 vs fixed/website 14:30.
