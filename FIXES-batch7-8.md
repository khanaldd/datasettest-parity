# Batch7/8 failure fixes (explore runs 51286777987–51286917837, 2026-12-23)
Local edits only: nothing pushed/run/downloaded. NOT PROVEN (no rerun yet).
Root cases/+harness/ canonical; batch7/batch8 copies synced.

## APK download/verify
- squeezer-694: size null->4215006/4120274 (log ls -l actual).
- kore-362: size null->3309008/3436199.
- owncloud-1842: size null->3989377/4272968.
- jellyfin-565: url was null (curl host "None"), not size. URLs set to
  official pattern .../releases/download/v2.4.4/jellyfin-android-v2.4.4-libre-release.apk
  and v2.5.0/...-v2.5.0-libre-release.apk (pattern evidenced v2.5.2);
  pinned sizes 7662424/19512913 unchanged — CI verify confirms/rejects.
  MPV companion URL still unpinned (gate remains).
- workflow (workflow-generic.yml + .github/workflows/prove.yml): size
  unpinned (null/None) now WARN+actual instead of failing vs "None"
  (tasks-1407 sizes still null, pin from next log); companion_apk in
  case.json is downloaded+size-verified, COMPANION_APK env set in
  emulator step (was never downloaded before).

## Compose start (all: ${VAR:?required} with no env in CI)
- wger-990, tasks-1407, invoiceninja-596, docspell-31: required vars ->
  made-up defaults (${VAR:-parity-madeup-...}; NC admin = PASS default).
- wger-990: added docker/nginx.conf proxy + volume (was nginx welcome).
- tasks-1407: admin user parityseed->parity (harness USER), trusted domains.
- invoiceninja-596: APP_KEY made-up default, REQUIRE_HTTPS=false.
- etar-1904: SQLITE_DATABASE (auto-install parityadmin).
- readyou-562: FreshRSS FRESHRSS_INSTALL/FRESHRSS_USER auto-install,
  api-enabled, parity/PASS, api-password=PASS (greader was 503);
  named data volume; docker/feed/parity.xml template (regenerate dates
  at seed: A/B now-2d, C now-30m).

## Emulator errors
- findroid-406 (jellyfin_common.auth): GET /Startup/User first (creates
  placeholder; POST alone 500s), retry POST, Complete only on success,
  skip if wizard already completed. Old code completed wizard after
  failed user POST -> auth 401 lockout.
- etar-1904: nc_common now defines mkcalendar/all_ics/delete_matching/
  ics_field/put_ics (import error; also unblocks opentasks-923/tasks-719).
  DAVx5 companion pinned in case.json (4.4.3.2-ose, 16308448B, same as
  jtx-1815); enable Personal collection after DAVx5 login.
- readyou-562: PKG=me.ash.reader; seed verifies GReader ClientLogin
  (named gate on 503/auth); common.launch empty-UI (ui=[]) wait/
  relaunch + foreground/logcat gate instead of field hunt on blank.
- opentasks-829: rewritten — NC seed (parityadmin->parity user, List 1/
  List 2 VTODO calendars, Parity task PUT in List 1, readback both),
  DAVx5 companion pinned+login+enable lists+sync, OpenTasks move route,
  sync poll. No setup_server_login on OpenTasks local-only home.
- lissen-296: common.tap_any skips full-screen rid hits (rid "login" =
  root [0,0][1080,2400] ate submit; Connect never tapped); seed creates
  ABS root parity/PASS via /init+/login (was 401 discovery, no account).
- koharia-100: common.setup_server_login exact-only onboarding walk
  (Welcome/theme Next) while no EditText; seed Komga claim admin
  (X-Komga-Email/-Password headers), app login user=parity@example.invalid.
- kitshn-352: same onboarding walk taps exact Next (desc); old substring
  entry matched "log in" inside welcome prose. Tandoor seed still stub
  (403 discovery) — next gate after login form.

## Compile/validate
- py_compile: harness/*.py, batch7/harness/*.py, batch8/harness/*.py OK.
- All cases/*/case.json + batch*/cases/*/case.json parse; all
  cases/*/docker/compose.yml YAML-parse; no ${VAR:?} left in the 15 cases.
- No docker locally: compose up / emulator / APK download NOT rerun.

## Remaining named gates (not fixed, do not claim proven)
tasks-1407 APK sizes null (pin from next log) + Tasks web pin;
jellyfin-565 MPV companion URL + subtitle fixture; kitshn Tandoor seed;
lissen podcast / koharia CBZ library / readyou feed dates+subscription
seeds still stub/discovery; findroid ~60min fixture + >=11min wait.
