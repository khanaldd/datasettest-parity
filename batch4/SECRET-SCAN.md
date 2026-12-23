# Batch4 secret scan (local prep, 2026-12-23)

Scope: all 111 files under batch4/ (cases + harness + README), excluding
__pycache__. Values never quoted in this report.

Hard patterns — 0 hits each:
- GitHub token (`gh[pousr]_…` / `github_pat_…`): 0
- AWS access key (`AKIA…`): 0
- Private key block: 0
- Bearer literal: 0 (harness builds `Bearer {token}` in memory only)
- JWT: 0
- Slack token: 0
- Basic-auth literal: 0 (harness base64-encodes made-up creds in memory)

Password/secret/token assignments reviewed by shape only:
- All 14 compose password lines: `${VAR:-<made-up default>}` env placeholders
  for the disposable local server (same made-up default as harness/common.py).
- immich-26280/bug-report.txt lines 45, 52: redaction markers (reporter's
  compose passwords were redacted in the source pack; verified marker shape,
  value not quoted).
- Harness `password=`/`token=` hits: code references (`None`, variable names,
  dict keys), no literal credentials.
- harness/common.py PASS default: made-up password for disposable servers,
  env-overridable (`PARITY_PASS`); same convention as batch2/batch3.

Verdict: clean for public-repo prep. Made-up accounts only; no real
credentials, tokens, or personal data in batch4. NOT PROVEN, nothing run.
