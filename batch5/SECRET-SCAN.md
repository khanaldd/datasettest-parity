# Batch5 secret scan (local prep, 2026-12-23)

Scope: all files under batch5/ (cases + harness + README + this report),
excluding __pycache__ (removed). Values never quoted in this report.
Scan run programmatically over 101 files before this report was written;
this report itself contains no credential values (pattern names only).

Hard patterns — 0 hits each:
- GitHub token: 0
- AWS access key: 0
- Private key block: 0
- Bearer-token literal: 0 (harness builds the header in memory only)
- JWT: 0
- Slack token: 0
- Basic-auth URL literal: 0 (readyou-398 DATABASE_URL uses an env
  placeholder with made-up default, not a literal credential)

Password/secret/token assignments reviewed by shape only:
- 16 compose lines: env placeholders with made-up defaults for the
  disposable local servers (same made-up default as harness/common.py).
- 4 harness hits: code references (env lookup / response-field access),
  no literal credentials.
- 3 other hits reviewed: two `if not token:` guards and one keyword
  argument passing the made-up/env password variable; no literals.
- harness/common.py PASS default: made-up password for disposable servers,
  env-overridable (PARITY_PASS); same convention as batch2/batch3/batch4.
- No APK files in batch5; no `:latest` image tags in any compose file.

Verdict: clean for public-repo prep. Made-up accounts only; no real
credentials, tokens, or personal data in batch5. NOT PROVEN, nothing run.
