# Seed — linkwarden-1617 (NOT YET RUN)
- Host http://127.0.0.1:10060; emulator app server http://10.0.2.2:10060. Made-up account only, password/token in env outside files.
- Register first account in web UI; create collection "Reading Parity"; ensure NO tag "Nature" exists; create access token for check.json.
- Reset between runs: delete the parity link and the Nature tag (fixed/website runs create it) via web/API, or wipe volumes.
- Verify: buggy 1.2.1 sign-in against server v2.14.1 (fallback v2.14.0), edit-sheet entry taps, archival fetch does not alter checked fields.
