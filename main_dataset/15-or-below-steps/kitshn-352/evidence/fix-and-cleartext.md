# Evidence — kitshn-352 (screening only, NOT-YET-RUN)
- Issue: https://github.com/kitshn-app/kitshn/issues/352 (2026-03-16, closed 2026-04-03, 0 comments)
- Fix: v2.0.9 release notes + commit line quoted in bug-report.txt (GitHub releases API, 2026-12-22).
- Cleartext: composeApp/src/androidMain/AndroidManifest.xml at v2.0.8 AND v2.0.9 contains android:usesCleartextTraffic="true" + networkSecurityConfig (raw.githubusercontent, 2026-12-22). Network config contents not fetched; prove gate.
- APK assets/digests from GitHub releases API; nothing downloaded.
- Cap conflict: merged RESOLUTION g3 counts kitshn 451(existing)+191+338=3/3 full; 191 is now REJECT and 338 READY-B, so ready+existing=2/3. Slot needs parent ruling.
