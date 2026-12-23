# Prep - openhab-1658 (LOCAL ONLY, NOT PROVEN, not pushed/dispatched/run)
READY-B confirmed in merged INDEX.md/MASTER-INDEX.md. Pack files copied verbatim (bug.md etc. still cite pack draft port; batch port is 12121).
APK URLs/sizes resolved by HTTP HEAD only (no download) 2026-12-23: buggy 2.10.3 vc214 https://f-droid.org/archive/org.openhab.habdroid_214.apk 10032458 B; fixed 2.11.0 vc232 https://f-droid.org/archive/org.openhab.habdroid_232.apk 10127314 B. SHA/signer/x86_64 libs UNKNOWN until runner download (workflow records them).
Task: set Color-item slider brightness to about 45 percent, keeping colour. Seed state `120,100,80`. Wrong {"hue": 0, "saturation": 0} vs right {"hue": 120, "saturation": 100}. Check: GET /rest/items/ParityLamp field state HSB hue,saturation (brightness approx 45 recorded raw, excluded from verdict dict).
Arms: explore=buggy x1 with dumps at every screen; full=buggy x3, fixed x3, second-route x1 (buggy, alternate gesture), website x1 separate script. Fresh install+clear and API state reset before each arm.
Gates/risks: see case.json gates.
