# openhab-3530 — Slider rounding issue with values below 1 (READY-B)
- Issue: https://github.com/openhab/openhab-android/issues/3530 opened 2023-11-26, 153w captured body. App 3.7.0, server 4.1.0.
- Fix: commit 1af4ac83ca64d5aac01c2db2633b16b772a82a35 "Increase precision when using slider with float (#3550) Closes #3530" 2024-01-09 (WidgetSlider BigDecimal); ancestor of 3.9.0-release-fdroid, not of 3.8.0-release-fdroid (clone-verified).
- Before: 3.8.0 versionCode 504 (last buggy stable; bug reported on 3.7.0). After: 3.9.0 versionCode 511 (first fixed stable). Official F-Droid archive pair org.openhab.habdroid_504.apk -> org.openhab.habdroid_511.apk; universal expected, x86_64/signer/size verify at download. NOT downloaded.
- Cleartext http://10.0.2.2:11320: exact both fdroid tags — mobile/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true", manifest networkSecurityConfig set (clone-verified 3.8.0/3.9.0).
- Server: openhab/openhab:4.1.0 (reported server version; Docker Hub tag verified, amd64 digest sha256:d40567ac1a36914b470e97831ec4537d94215367fccb28fb93fe205e60a84c27), host 127.0.0.1:11320->8080.
- Website same task: openHAB BasicUI sitemap slider min0/max1/step0.1, move to far right; item state = 1.
- Wrong server-saved: buggy WidgetSlider valueTo = 1 - (1 rem 0.1f) = 0.90000004 (float math reproduced at screening), so slider max sends item update 0.90000004 and 1.0 is unselectable; fixed BigDecimal rem = 0, max sends 1. onValueUpdate -> sendItemUpdate(state.withValue(value)) clone-verified.
- Honest post-sign-in actions: 3 (tier B; open sitemap, drag/tap slider to far right, release). Slider gesture determinism: tap at extreme right end / drag to end stop, value clamps to valueTo.
- Cap: openHAB ready 2/3 (1107,1658) + this = 3/3 FULL. Dedupe: distinct from 1107 setpoint-unit and 1658 color-slider; no openhab-3530 in merged.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Open seeded parity sitemap
2. Drag slider thumb to far right end (or tap extreme right of track)
3. Release

## Check
{
  "endpoint": "/rest/items/Test_Item",
  "method": "GET",
  "field": "state",
  "right": "1",
  "wrong": "0.90000004 (approx, float string)",
  "note": "NOT YET RUN; reset item state 0 before each arm"
}
