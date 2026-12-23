# openhab-1107 — Temperature setpoint sends update in incorrect unit
- Verdict: **READY-B** (sub-12, screening only, NOT PROVEN, nothing run/downloaded)
- Issue: https://github.com/openhab/openhab-android/issues/1107 opened 2018-11-21, closed 2019-01-23. 82w, short-clear (exact wrong/right values, web correct stated).
- Fix: PR #1146 "Fix Units-of-Measurement (UoM) handling" merged 2019-01-23 (95caa3468594b5709e7f8018f27cfe247a4260e7). App fix, not server. Same PR also closed #1097/#1148 (same cause — do not pack separately, cap/cause dedupe).
- Before: 2.4.0 (F-Droid archive, versionCode 91, tag 2.4.0-release-fdroid; report 2018-11-21, app version unstated, 2.4.0 released 2018-11-07 per archive listing). After: 2.6.0 (versionCode 114, tag 2.6.0-release-fdroid, 2019-03-07 archive; first stable after PR1146, beta 2.5.9-beta already fixed per #1097 comment). Package org.openhab.habdroid, universal APK (no native-code split evidenced; x86_64 install gate at prove).
- Cleartext exact both tags: 2.4.0 targetSdkVersion 27, no networkSecurityConfig (cleartext permitted by default pre-28); 2.6.0 targetSdk 27 + network_security_config.xml base-config cleartextTrafficPermitted="true" (raw source verified 2026-12-22). Plain http://10.0.2.2:9605 allowed both.
- Server: openhab/openhab:2.4.0 (Docker Hub amd64 digest sha256:8135031d19722acb51e6a1f0647e6b717cc1cce88cfa8db2eca3cea43ac6d6ef verified at screening; era Nov-2018, report server version unstated — compat gate at seed). Port 9605. Basic UI is the website arm.
- Website equivalence: Basic UI setpoint on same sitemap sends 72 with °F unit, item state stays 72 °F (report: "does not occur in the web interface").
- Wrong saved server data (not display): app sends bare 72, server interprets as 72 °C = 161.6 °F; REST GET /rest/items/<item> state shows ~161.6 °F. Right: state 72 °F. Entity-state config saved wrong via API-visible state.
- Cap: openHAB 0/3 in merged (136) + existing dataset. Dedupe: not in merged, not existing.
- Gates at prove: signer match F-Droid pair; seed Number:Temperature item with °F stateDescription + Setpoint sitemap (min/max/step in °F), deterministic 3x buggy ->161.6°F, 3x fixed + 1x Basic UI ->72°F; confirm setpoint dialog route/labels recount.

## App steps (post-sign-in, honest count ~4, tier B)
1. Open sitemap (tap sitemap name if picker shown)
2. Tap setpoint value to open picker dialog
3. Scroll/select 72
4. Tap OK/confirm
## Website steps (Basic UI)
1. Open same sitemap in Basic UI
2. Tap + / set setpoint to 72 °F and confirm
## Neutral goal
Set the thermostat setpoint to 72 degrees Fahrenheit.
