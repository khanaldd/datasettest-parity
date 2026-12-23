# Parity prove batch3 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

Next 8 READY cases from parity-new-bugs-merged/INDEX.md, excluding the 18 in
../cases/ (and batch2/batch-misc/batch-openhab/batch-qbit/batch-trans picks).
All tier A, longer/complex preferred, 1–3 service docker, exact APK URL+size
from APK-DOWNLOAD-LIST.md (AW5-resolved). Ports 12300–12307.

| Case | Tier | Port | Server | Wrong -> Right |
|---|---|---:|---|---|
| waterfly-795 | A | 12300 | fireflyiii/core:version-6.7.3 (sqlite) | budget null -> Parity Monthly Food |
| vicu-98 | A | 12301 | vikunja/vikunja:2.8.0 | due_time null -> 13:05 (+1d) |
| vicu-99 | A | 12302 | vikunja/vikunja:2.8.0 | reminder_at_due false -> true (+2d 10:30) |
| grocy-731 | A | 12303 | lscr.io/linuxserver/grocy:v4.0.0-ls205 | list Default -> Weekend |
| owncloud-4222 | A | 12304 | owncloud/server:10.13.4 | copy absent -> present (class caveat: missing object) |
| capy-983 | A | 12305 | miniflux:2.2.6 + postgres + nginx fixture | unread [B,C] -> [] |
| lagrange-288 | A | 12306 | bookorbit:3.3.0 + pgvector | progress <=30/track1 -> >50/track4 |
| kashcal-340 | A | 12307 | library/nextcloud:32.0.10-apache | ORGANIZER principal path -> mailto |

Pattern: ../batch2 (case.json compose/health/app_script/web_script repo-root
relative under batch3/; verdict: `python3 batch3/harness/verdict.py <case> <mode>`,
BATCH3_ROOT override). Arms: MODE=explore one buggy arm + website seed/login/DOM
dumps; full = buggy x3, fixed x3, second-route (buggy, alt order/route),
website x1. Every screen/step dumps UI/DOM + screenshot to EVIDENCE_DIR;
`*-before-save` / `*-after-save` naming on every save (app + web). API
seed/check in each prove_ script (reset same-title/object each arm, raw
responses printed, gates raise instead of UI-only proof). Made-up accounts
only (common.py defaults / env override); tokens in memory, never printed.

Explore-lock risks (named, not hidden): Firefly register/PAT endpoint +
Waterfly login/default-source + budget-limit listing; Vicu package discovery
(pm diff), picker/typed-text labels, reminder JSON shape, TZ; Grocy default
admin/admin + API-key/app-login shape, list/product form labels, server 4.0.0
vs app 3.2.1 compat; ownCloud copy-destination UI + web keep-both naming +
missing-object class ruling; Capy exactly-12 navigation gate, feed order
A-newest fixture calibration, private feed fetch, Reader-API account setup;
BookOrbit setup/login/library-scan/progress API routes (discovery prints,
unknown -> NOT_PROVEN), multipart grouping, MP3 fixture, sync timing;
KashCal calendar-app install for web arm, principal-shape trigger on NC
32.0.10, attendee picker, date picker.
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
