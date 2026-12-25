# Seed (proof time only)
1. Start compose; create admin via web onboarding (made-up account, env password).
2. Upload one JPEG with EXIF DateTimeOriginal 2026-03-14 19:49 and NO OffsetTimeOriginal/timezone (Messenger-like; reporter: locally-taken assets with timezone change correctly, only timezone-less assets shift) into album "Harbour Trip" via API; record asset id and before-state exifInfo.timeZone/localDateTime. A UTC-stamped asset may not trigger the bug — do not seed one.
3. App server URL: http://10.0.2.2:12404
4. g2: pin and record emulator timezone (distinct from goal UTC+06:00); record before-state exifInfo for every fresh seed; if v3.0.0 app refuses v2.7.5 server or cleartext is off in exact v3.0.0 APK, stop and revert to HOLD (see ../RESOLUTION-g2.md).
