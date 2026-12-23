# Validation / prove gates — nextcloud-7925 (READY-A, not proven)
1. Download list + Samarg OK; signer/SHA both APKs same channel; x86_64 install.
2. Buggy 3.15.0: journey as in bug.md; OCS shares API path must be /A (wrong) — if path is /A/B and only email text wrong, downgrade to HOLD/reject (no wrong saved data).
3. Fixed 3.15.1 + website (same NC 20.0.6): share path /A/B.
4. Device recount >=12 for tier A, else relabel tier B.
5. Repeat buggy twice (determinism); cleartext sign-in http://10.0.2.2:12502 both arms.

Status: NOT-YET-RUN — screening only, nothing downloaded/run.
