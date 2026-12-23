# Prep - openhab-1107 (LOCAL ONLY, NOT PROVEN, not pushed/dispatched/run)
READY-B confirmed in merged INDEX.md/MASTER-INDEX.md. Pack files copied verbatim (bug.md etc. still cite pack draft port; batch port is 12122).
APK URLs/sizes resolved by HTTP HEAD only (no download) 2026-12-23: buggy 2.4.0 vc91 https://f-droid.org/archive/org.openhab.habdroid_91.apk 4893469 B; fixed 2.6.0 vc114 https://f-droid.org/archive/org.openhab.habdroid_114.apk 5428574 B. SHA/signer/x86_64 libs UNKNOWN until runner download (workflow records them).
Task: set thermostat setpoint to 72 degrees Fahrenheit (seed 70 F). Seed state `70 °F`. Wrong {"fahrenheit": 161.6} vs right {"fahrenheit": 72.0}. Check: GET /rest/items/Thermostat_Setpoint field state, parsed to Fahrenheit (round 1dp; raw state logged).
Arms: explore=buggy x1 with dumps at every screen; full=buggy x3, fixed x3, second-route x1 (buggy, alternate gesture), website x1 separate script. Fresh install+clear and API state reset before each arm.
Gates/risks: see case.json gates.
