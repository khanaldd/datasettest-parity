# Validation - NOT YET RUN
Screening only: no APK downloaded, no emulator/Docker started, nothing reproduced. READY-B is ready-to-prove, not proven.

Pre-prove gates:
- Samarg OK on APK download list (v1.3.12 + v1.3.14 x86_64 gplay signed APKs, sizes in apk-before/after.txt) and word on whether other tests on emulator-5554 are finished. Never touch emulator-5554/parity* containers/ports 8780-8782.
- At download: verify SHA-256 (compute; UNKNOWN in screening), same signer both arms, internal versionName/versionCode (esp. v1.3.14, whose listed asset sizes are byte-identical to v1.3.13), x86_64 native libs present.
- Confirm fixed-arm choice: v1.3.14 corrective (pack default) vs strict first-fixed v1.3.13 (incremental-sync breakage risk).

Prove procedure:
- Seed per docker/seed.md (synapse v1.50.1 on 127.0.0.1:12809, element-web v1.10.1 on 127.0.0.1:12810, unencrypted room, seeded message "testo pesto <3 blabla", identical markdown setting both app arms, recorded).
- Buggy v1.3.12: reply "blubb blibli <3 testo" 3x fresh; formatted_body suffix after </mx-reply> must be raw "blubb blibli <3 testo" every time.
- Fixed v1.3.14: same task 3x fresh; suffix must be "blubb blibli &lt;3 testo" every time (confirm no <p> wrapping remains in suffix).
- Website Element Web v1.10.1: same task 1x; suffix must be "blubb blibli &lt;3 testo" and still use </mx-reply> fallback form.
- Readback via /_matrix/client/r0/rooms/{roomId}/messages or /sync; quoted blockquote part excluded from oracle.

Downgrade/reject if: buggy suffix is escaped, fixed or web suffix is raw, web arm no longer emits </mx-reply> suffix oracle, markdown seeding cannot be identical both arms, APK signer/version mismatch, or x86_64 APK fails to install.
