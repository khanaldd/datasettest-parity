# openhab-1658 — Slider on Color item wipes hue/saturation (READY-B)
- Verdict: **READY-B** (sub-12, screening only, NOT PROVEN, nothing run/downloaded)
- Issue: https://github.com/openhab/openhab-android/issues/1658 opened 2019-11-06 by Andrea-Cecchi (user report, not fix author). 5265w incl logs, 255w substantive pre-logs. App 2.10.3, server openHAB 2.4.0. "Colorpicker switch and slider item in the app reset to 0 or off state when changing color or changing brightness with the slider"; expected "Preserve the state like other ui's do".
- Fix: PR #1660 "Fix slider behavior for color items" by maniac103, merged 2019-11-07, merge e6e9523519fc13d1a147f0c67da5d2120988c0b7, "Fixes #1658". PR body: item update sent e.g. '45.0' as brightness, which yielded HSB state '0,0,45.0' which app couldn't parse; fix sends integer progress. App fix, not server.
- Wrong saved server data (not display): seed Color item state 120,100,80 (hue,sat,brightness). Buggy slider brightness change sends float percent; server HSB becomes 0,0,<brightness> — hue/saturation wiped, REST-visible. Right: 120,100,<new brightness>. Check hue/sat only, so exact slider landing value need not be exact.
- Before: 2.10.3 (versionCode 214, tag 2.10.3-release-fdroid, reported version). After: 2.11.0 (versionCode 232, tag 2.11.0-release-fdroid, first stable release after PR1660 merge 2019-11-07; verify no 2.10.x stable intervened — tags show 2.10.3 then 2.11.0 stable). F-Droid archive org.openhab.habdroid official pair, universal APK expected, x86_64/signer/size verify at download-OK. NOT downloaded.
- Cleartext exact both tags (raw source verified 2026-12-22): targetSdkVersion 29 both; mobile/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true" both; manifest package org.openhab.habdroid + networkSecurityConfig. Plain http://10.0.2.2:9623 allowed both.
- Server: openhab/openhab:2.4.0 (reported server; amd64 digest sha256:8135031d19722acb51e6a1f0647e6b717cc1cce88cfa8db2eca3cea43ac6d6ef verified in merged openhab-1107 screening). Port 127.0.0.1:9623->8080 tentative.
- Website same task: Basic UI slider on same sitemap Color item — sends integer percent, preserves hue/sat (report: other UIs preserve state; prove gate).
- Honest post-sign-in actions: ~3 (tier B; open sitemap, tap/drag slider to lower brightness, release). Sign-in/server setup/readback excluded, no padding.
- Cap: openHAB ready 1107 (1/3) + this = 2/3. 305/118/2002 REJECT in V1, not counted. Dedupe: not in merged155, distinct cause from 1107 (UoM setpoint) and 2002 (String-item colorpicker brightness, rejected).
- Prove gates: signer match F-Droid pair; seed dummy Color item (no binding/MQTT/rule needed — report's MQTT rule is downstream, not seed requirement) state 120,100,80 via REST, sitemap Slider item; deterministic 3x buggy -> hue=0,sat=0; 3x fixed + 1x Basic UI -> hue=120,sat=100. Downgrade if buggy float percent is rejected/no-change on 2.4.0 (missing-save) or Basic UI also wipes hue/sat.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Open seeded sitemap (tap sitemap name if picker shown)
2. Tap slider track at ~45% position (or drag thumb to ~45)
3. Release / confirm if dialog shown
## Website steps (Basic UI)
1. Open same sitemap in Basic UI
2. Set same slider to ~45%
## Neutral goal
Dim the coloured lamp to about 45 percent brightness, keeping its colour.

## Check
{
  "endpoint": "/rest/items/ParityLamp",
  "method": "GET",
  "field": "state (HSB hue,saturation,brightness)",
  "right": "120,100,<~45>",
  "wrong": "0,0,<~45.0> (hue/saturation wiped)",
  "note": "NOT YET RUN; assert hue/sat, brightness approximate"
}
