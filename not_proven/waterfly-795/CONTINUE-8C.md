# waterfly-795 — CONTINUE-8C re-attempt (2026-12-25 UTC): NOT PROVEN stands

Prior locked full run 51618346031: buggy 0/3 wrong, fixed 3/3 right,
website right, second route right; all saved budget_name
"Parity Monthly Food". That route entered from Dashboard with source
empty, manually selected the default source, never opened the budget
dropdown before switching, cleared text to switch source, and the
budget initial list appeared on tap in the buggy build.

Upstream issue comments (dreautall/waterfly-iii#795) clarify the bug:
reporter 2026-05-31 — any account works when the form first loads,
switching source breaks the budget autocomplete; maintainer
2026-06-05 — the initial autocomplete list does not pop up after
changing the account, typing a letter shows suggestions (workaround).
Fix was the transaction-screen rewrite PR #789, in v1.3.0.

Faithful-route explores (harness commits 5f68838, 361008b, ca13662):
- v1 account-entry prefilled default source + dest/category + budget
  dropdown opened pre-switch (list present) + switch + tap-only
  budget (no typing workaround): buggy explore 51737113664 saved
  budget_name=null (all other fields right), BUT fixed explore
  51741368513 also had no initial list and saved budget_name=null.
  Pre-opening breaks both builds; no differential.
- v2 same route without budget pre-open: buggy explore 51744717753
  and fixed explore 51744725583 both showed the initial list on tap,
  selected it, saved budget_name="Parity Monthly Food". No
  differential.
- Run 51734007652 was cancelled: stuck 22 min in the Tools apt-get
  step before any case code ran (runner flake, no evidence).

No route found where buggy saves wrong and fixed/website save right,
so no locked full rerun was dispatched. Verdict remains NOT_PROVEN
0/3 / 3/3 / website True, verified steps 15 (locked run). Case stays
in not_proven/ only; nothing in proved_dataset/ or main_dataset/.
