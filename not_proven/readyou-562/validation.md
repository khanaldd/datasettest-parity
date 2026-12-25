# Validation — NOT_PROVEN (buggy route unavailable in official release)

- Case: readyou-562
- Status: NOT_PROVEN. Not counted as proven.
- Pair: ReadYou 0.9.11 (buggy) -> 0.9.12 (fixed); server FreshRSS 1.23.1, GReader API.
- Website: RIGHT — run https://github.com/khanaldd/datasettest-parity/actions/runs/51747308462
  FreshRSS web "Mark as read -> Older than one day": A read, B read, C unread.
  (Seed backdates FreshRSS entry id/date for A/B to 2d ago: website idMax
  filter uses received time, not pubDate.)
- Buggy app: route does not exist in official 0.9.11 release. Add-accounts
  screen shows Google Reader / FreshRSS greyed out and non-tappable
  (evidence/screenshots/explore-buggy-manual-probe.png; explore runs
  51735875846, 51738613947, 51745924091). Google Reader + FreshRSS account
  support shipped in 0.9.12 (changelog: "Support Google Reader API and
  FreshRSS API #536"), the same release carrying the #562 fix (PR #582).
  Reporter used a pre-release/nightly build labelled 0.9.11; no official
  pre-fix APK with the route enabled exists in GitHub releases
  (0.9.11 -> 0.9.12 are consecutive releases, no nightly assets).
- Fixed app explore (51748959174): Google Reader form opens in 0.9.12,
  confirming route enabled only from fixed release.
- Verdict: cannot reproduce buggy-wrong with official pair; NOT_PROVEN.
  No full buggy3/fixed3 run dispatched (buggy arm impossible).
