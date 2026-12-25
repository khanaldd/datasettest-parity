# Validation — NOT_PROVEN (pair unavailable, CONTINUE-3D 2026-12-25)

Attempted despite cap/shape/label per Samarg direction. No CI run possible:
no buggy/fixed Android APK pair exists to download in-runner.

Evidence checked 2026-12-25:
- KDE stable-releases F-Droid index (cdn.kde.org/android/stable-releases/fdroid/repo/index-v2.json):
  org.kde.tokodon versions = only 26.08.2 (arm64-v8a 36022576, x86_64 35489202, two builds).
  No 25.12.2 (buggy) or 25.12.3 (first fixed, changelog fix for kde#514304).
- KDE nightly F-Droid index: only 27.03.70 nightly (x86_64 36072903). No archive pair.
- archive.org search tokodon: only tokodon-v25.08.2 APK item; no 25.12.2/25.12.3.
- x86_64 builds exist for current versions, so ABI is not the blocker; the
  version pair is absent. Substituting 26.08.2/nightly for both arms cannot
  show buggy-wrong vs fixed-right.
- Second blocker unchanged: Mastodon server requires https domain/OAuth;
  plain http://10.0.2.2 instance login unverified/likely fatal, self-signed
  https would fail app trust. Verbatim Bugzilla body also not retrieved.

Verdict: NOT_PROVEN (no verdict on bug itself; pair unavailable). Not counted proved.
Steps incl login would be ~14 (instance, login OAuth, open post, overflow, edit,
2x alt text, save) — pack estimate, not verified, no run.

## CONTINUE-3D-RERUN recheck 2026-12-25
Remote first: not in proved_dataset/not_proven/cases on
khanaldd/datasettest-parity (all 404, gh.py paced); local pack was unpushed.
Fresh web check: KDE/tokodon README still says Android only via KDE Nightly
F-Droid repository; no 25.12.2/25.12.3 Android APK pair found. Verdict stands:
NOT_PROVEN, pair unavailable, no CI dispatch possible.
