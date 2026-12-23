# Validation — NOT YET RUN

Screening only: no APK downloaded, no emulator, no Docker run, nothing proven.
Verdict: HOLD. Gates: GHCR exact tag unverified; multipart seed grouping in BookOrbit unverified; progress-sync timing/determinism; website same-task unverified; API route TBD.

Prove procedure: resolve gates first; then buggy APK run, fixed APK run, website run on fresh seeded server each; compare via check.json endpoint; reproduce directly by hand/fixed tap script.
Downgrade to REJECT if: gate cannot be resolved, journey <12 honest actions, website same task also wrong/absent, or bug does not reproduce deterministically.
