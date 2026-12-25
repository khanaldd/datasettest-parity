# tasks-1672 — CONTINUE-8C re-check (2026-12-25 UTC): NOT PROVEN stands, no rerun

Website kill-check runs 51715898336 and 51716688725 (NC 31.0.4 +
Nextcloud Tasks 0.18.1, still the latest release at re-check):
no global tag rename anywhere — tags are per-task CATEGORIES only,
rename_affordances [], oracle_global_rename_found false, server
readback unchanged. Same-task website oracle is impossible; per-task
tag editing is a different task, no API-oracle substitute.

The APK pair is in fact verified (contrary to the older pack
blocker): fix commit 22a8f3a87e0abae6f343e10c3b982d54a725a599;
last-buggy stable 15.7.2, first-fixed stable 15.7.3, CI
size/badging-verified, never installed because the oracle gate
failed first. Cap note from screening also stands. No alternate
server pin adds global tag rename (older NC Tasks also lacks it per
audit). Revisit only if Nextcloud Tasks ships global tag rename.

Verdict remains NOT_PROVEN (oracle-impossible), buggy/fixed arms
never run, no verified step count. Stays in not_proven/ only.
