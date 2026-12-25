# koharia-72 — Marking a book as unread in Koharia doesn't mark it unread in Komga
- Verdict: **READY-B** (sub-12, screening only, NOT PROVEN, nothing run/downloaded)
- Issue: https://github.com/Mister-album/Koharia/issues/72 opened 2026-08-16, Koharia 0.3.0, Android 13. Substantive ~45w (template-inflated 189w), short-clear.
- Fix: PR #75 https://github.com/Mister-album/Koharia/pull/75 merged 2026-08-18 (060668bf9e04fc37aa775ba8cfab15e3655bac90) "Fix Komga unread and progress synchronization" — synchronize read/unread actions with Komga. App fix, not server.
- Before: v0.3.0 (2026-07-29, reported version, last release before fix). After: v0.4.1 (2026-08-19, first release after PR75 merge; notes cite Komga progress-sync work). Official x86_64 assets both (see apk-*.txt).
- Cleartext exact both tags: app/src/main/res/xml/network_security_config.xml cleartextTrafficPermitted="true" at v0.3.0 and v0.4.1 (raw source verified 2026-12-22).
- Server: Komga gotson/komga:1.27.1 (Docker Hub amd64 digest sha256:2912fb1b644a443fc645492d145e8c897928be25f5c8083830f8f0e748a75624 verified at screening; era Sep-2026, report server version unstated — compat gate at seed). Port 9586.
- Website: Komga web UI mark book unread deletes read progress — same task, correct.
- Wrong server data: after app mark-unread, Komga API readProgress remains completed=true/page=last (persists on refresh/other device per report). Right: readProgress absent/completed=false. Precedent komelia-105 absent-progress-update READY-B.
- Cap: Koharia 0/3 (Komelia separate app, tracked separately). Dedupe: not in merged MASTER (124), not existing dataset (Komelia 109 existing is different app/issue).
- Gates at prove: signer match both APKs; seed a read book (completed progress via API/web), deterministic 3x buggy stays completed, 3x fixed + 1x web clears; UI labels/long-press route recount.

## App steps (post-sign-in, honest count 4)
1. Tap series containing a read book
2. Long-press the read book
3. Tap Mark as unread
4. Confirm if dialog shown (count only if present; floor 3)
