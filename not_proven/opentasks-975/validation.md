# Validation — NOT_PROVEN (CONTINUE-3D-RERUN 2026-12-25)

Attempted despite cap/shape/label per Samarg direction. Steps incl login
claimed 16-19 (ranked), not verified — buggy crashes before save.

Pair: buggy OpenTasks 1.2.4 vc80100 (3,180,601 B), fixed 1.3.0 vc80800
(3,163,955 B), F-Droid archive via lysator mirror, downloaded in CI only.
Companion DAVx5 4.4.3.2-ose. Server Nextcloud 31.0.8-apache port 12972.
Check: CalDAV VTODO DESCRIPTION. Wrong predicted "Line 1\nLine 2",
right "Line 1\nLine 2\n[]- Line 3\nLine 4\nLine 5" (reporter test 1.2).

Evidence:
- Website kill-check PASS run 51752729398: NC Tasks web saved full
  description, website_right=true (old 4-line DESC; same field/mechanism).
- Create-in-app explore buggy 51770118982 AND fixed 51772075970: both save
  identical checklist format "Line 1\n\n- [ ] []- Line 3\n- [ ] Line 4\n
  - [ ] Line 5\n- [ ]" — no truncation, no discrimination.
- Seeded reporter route explore 51777758294: VTODO syncs down (1 task,
  full description preview), server retains full after DAVx5 setup sync;
  tapping task title crashes buggy to DAVx5 foreground, no save/writeback.
- Checkbox tap 51779850383 and long-press 51781563497: same crash to
  DAVx5, server description unchanged/full after sync.
- Cancelled stuck-checkout run 51773970546 (no verdict).

Verdict: NOT_PROVEN. Buggy 1.2.4 crashes on task interaction with this
description (cf. issue #286 side effect) before any wrong data is saved;
server data stays right. Crash-only is not wrong-saved-data proof.
Not counted proved. Unlock: reporter-era DAVx5 3.3.6 sync-down writeback
(not on GitHub releases; F-Droid archive only, UI automation unbuilt) or
a save trigger that does not render the task.
