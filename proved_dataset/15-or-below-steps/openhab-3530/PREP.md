# Prep - openhab-3530 (LOCAL ONLY, NOT PROVEN, not pushed/dispatched/run)
READY-B confirmed in merged INDEX.md/MASTER-INDEX.md. Pack files copied verbatim (bug.md etc. still cite pack draft port; batch port is 12120).
APK URLs/sizes resolved by HTTP HEAD only (no download) 2026-12-23: buggy 3.8.0 vc504 https://f-droid.org/archive/org.openhab.habdroid_504.apk 8027300 B; fixed 3.9.0 vc511 https://f-droid.org/archive/org.openhab.habdroid_511.apk 8052962 B. SHA/signer/x86_64 libs UNKNOWN until runner download (workflow records them).
Task: drag/key slider (min0 max1 step0.1) to far right/max, release. Seed state `0`. Wrong {"state": 0.90000004} vs right {"state": 1.0}. Check: GET /rest/items/Test_Item field state (float, rounded 8dp).
Arms: explore=buggy x1 with dumps at every screen; full=buggy x3, fixed x3, second-route x1 (buggy, alternate gesture), website x1 separate script. Fresh install+clear and API state reset before each arm.
Gates/risks: see case.json gates.
