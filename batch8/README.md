# Parity prove batch8 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

10 READY-B cases from the END of parity-new-bugs-merged/INDEX.md (82 ready:
27A+55B), excluding the 47 in ../cases/ and avoiding the next-in-INDEX
cases batch7 likely takes (nextcloud-talk-5420 … invoiceninja-596 etc.).
Taken in reverse INDEX order: fluffychat-3997, opentasks-829, jellyfin-565,
etar-1904, squeezer-694, kore-362, findroid-406, element-1757,
element-1506, tasks-1407. Ports 12800–12813. No verdict.py (per instruction).

| Case | Tier | Port(s) | Server | Wrong -> Right |
|---|---|---:|---|---|
| fluffychat-3997 | B | 12800,12801 | synapse v1.167.1 + element-web v1.12.38 | forwarded m.relates_to m.thread -> absent |
| opentasks-829 | B | 12802 | nextcloud 31.0.8 + Tasks web gate | task in List1+List2 -> List2 only |
| jellyfin-565 | B | 12803 | jellyfin 10.7.7 | resume ~660951ms sum -> ~360000ms |
| etar-1904 | B | 12804 | nextcloud 31.0.8 + Calendar gate | DTSTART chosen-1d -> chosen 10:00 |
| squeezer-694 | B | 12805,12806 | LMS 8.2.0 + squeezelite | alarm 540s -> 32400s |
| kore-362 | B | 12807 | kodi-headless Krypton | playlist random/other -> [Parity Song E] |
| findroid-406 | B | 12808 | jellyfin 10.8.10 | Played + pos>0 -> Played + pos 0 |
| element-1757 | B | 12809,12810 | synapse v1.50.1 + element-web v1.10.1 | suffix raw <3 -> &lt;3 |
| element-1506 | B | 12811,12812 | synapse v1.21.2 + element-web v1.7.13 | body markdown-link mention -> plain |
| tasks-1407 | B | 12813 | nextcloud 31.0.9 + postgres 16.4 | copied subtasks no RELATED-TO -> parent UID |

Pattern: ../batch6 (case.json compose/health/app_script/web_script repo-root
relative under batch8/). Arms: MODE=explore one buggy arm + website
seed/login/DOM dumps; full = buggy x3, fixed x3, second-route (buggy, alt
route), website x1. Every screen/step dumps UI/DOM + screenshot to
EVIDENCE_DIR; `*-before-save` / `*-after-save` naming on every save (app +
web). API seed/check in each prove_ script (fresh room/object per arm, raw
responses printed, seed gates raise instead of UI-only proof). Made-up
accounts only (common.py defaults / env override); tokens in memory, never
printed. Companions via COMPANION_APK: DAVx5 4.4.3.2-ose (opentasks-829,
etar-1904), MPV 2022-07-30 x86_64 (jellyfin-565). All harness .py compile
(py_compile); nothing executed.

Explore-lock risks (named, not hidden): FluffyChat dart:io http homeserver
gate + forward-dialog labels; OpenTasks DAVx5 account/sync + Tasks web
tarball pin + duplicate-restore poll determinism; Jellyfin subtitle-bearing
fixture HARD gate, exact libre APK asset URLs unresolved in pack (case.json
url null, do not guess), MPV seek/stop controls, web-player oracle;
Etar date/time picker shape, TZ America/New_York pin, NC Calendar app pin;
Squeezer squeezelite player connection, Settings/Alarm Clock route only,
picker shape; Kore >=5-song library seed/scan, Chorus2 play control;
Findroid ~60min fixture, download/offline labels, >=11min wait per arm;
Element-1757 v1.3.14 internal-version verify, reply affordance, markdown
setting identical both arms; Element-1506 markdown ON seeding, mention
suggestion labels; Tasks-1407 copy/move labels in 12.7, Tasks web duplicate
affordance + tarball pin, F-Droid mirror verify.
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
Secret scan: see SECRET-SCAN.md.
