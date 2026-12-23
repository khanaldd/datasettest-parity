# Batch9 secret scan (local prep, 2026-12-23)

Scope: all files under batch9/ (cases + harness + README + this file),
excluding __pycache__ (removed after py_compile). Values never quoted.
Initial scan 229 files before README/this file; re-scanned after adding
them: 231 files, same 0 hard-pattern hits.

Hard patterns — 0 hits each:
- GitHub token (gh-prefixed / fine-grained PAT shapes): 0
- AWS access key (`AKIA…`): 0
- Private key block: 0
- Bearer <literal>: 0 (harness builds `Bearer {token}` in memory only)
- JWT: 0
- Slack token: 0
- Basic-auth literal: 0 (harness base64-encodes made-up creds in memory)

Password/secret/token assignments reviewed by shape only:
- All 25 compose password/secret-key assignments across 17 cases:
  `${PARITY_PASS:-<made-up default>}` / env placeholders for the
  disposable local servers (25 env / 0 literal). Source-pack literal
  assignments were normalized, not carried into batch9 compose;
  flow-style environment entries rewritten where quoting required it
  (compose YAML parses 17/17).
- Harness: no literal password/secret/token assignments; tokens/PATs
  held in memory only, never printed. harness/common.py PASS default is
  the made-up password for disposable servers, env-overridable
  (`PARITY_PASS`), same convention as batch2–batch8. The documented
  first-run Shiori owner login attempt in prove_shiori53.py is the
  product's public default for a fresh local DB, used only to create
  the made-up parity account (cf. shiori-49 harness).
- bug-report.txt files verbatim/untouched (incl. old ports): no
  credentials found by the hard-pattern scan.

Verdict: clean for public-repo prep. Made-up accounts only; no real
credentials, tokens, or personal data in batch9. NOT PROVEN, nothing run.
