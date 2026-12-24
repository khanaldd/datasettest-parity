# Seed — paperless-mobile-303 (NOT YET RUN)
- Emulator URL: http://10.0.2.2:12501 (cleartext gate in bug.md must pass first)
- Made-up test account only; no real credentials in files.
- Seed fixtures per bug.md app steps; reset/reseed between buggy/fixed/website runs.
- Verify at prove time: server tag exists, app/server version compat, UI labels, check.json endpoint/field, signer match or fresh install.

- G1: verify ghcr tag exact (1.17.4 vs v1.17.4), pin aux redis/postgres, seed owner=test user + inbox tag + correspondent/type/tag fixtures, reset owner/inbox between routes.
