# Validation — nextcloud-deck-1887

Status: **NOT YET RUN**. Screening only: no APK downloaded, no Docker/emulator
started, no PC access, nothing posted/pushed.

## To run later (with Samarg OK on APK download list + emulator/Docker)
1. Record exact F-Droid archive APK URLs/sizes/SHA256/signer/ABI for Deck 1.24.8,
   Deck 1.25.3 and Files companion; confirm x86_64 install + cleartext in manifests.
2. Pin Nextcloud image (reported 34.0.1 or closest contemporary, state which) +
   Deck server app 1.18.2; start compose on 127.0.0.1:12400 only.
3. Seed per docker/seed.md; capture API before-state (color FF5733).
4. Before APK x3, after APK x3, website x1, second route (description-only edit,
   before APK) x1; reset card via API between runs; screenshots before save/after.
5. Pass = before color null 3/3, after+website color FF5733, other fields equal.
   Any disagreeing run = NOT PROVEN. SSO-over-http failure = BLOCKED with evidence.
