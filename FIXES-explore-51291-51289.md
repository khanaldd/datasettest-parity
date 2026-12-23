# Explore failure fixes (runs 51291*/51289*, 2026-12-23)

Local edits only: nothing pushed, dispatched, downloaded, or rerun.
NOT PROVEN. Root `cases/`+`harness/` canonical; batch3/7/8/openhab
copies of the touched cases/harness synced.
Validation: `py_compile harness/*.py batch7/harness/*.py
batch8/harness/*.py` OK; compose YAML + case.json parse OK for all 15
cases; workflow YAML OK; tap_any unit check (exact label beats
substring-rid) OK. No docker/emulator locally, so no compose-up rerun.

Key context: several dispatched runs used an older workflow than the
local one (no companion download step, APK size test vs "None"), so the
local workflow + harness + cases must be pushed together before rerun,
or etar/opentasks will hit the identical companion gate.

## Shared fixes
- `harness/common.py tap_any`: exact-rid, then exact label, then
  substring-rid, then substring label. Substring rid matching was a
  trap (lissen submit rid "login" matched the Settings-gear container).
- `harness/api.py Client.req`: spaces in path percent-encoded
  (unquoted `SearchTerm=Parity Movie` crashed urllib, lookup returned
  [] silently).
- Workflow (`workflow-generic.yml` = `.github/workflows/prove.yml`):
  startup health loop fails fast with `docker ps -a` + `docker logs
  --tail 200` when a container exits non-zero (capy/vicu/openhab
  exited(1) immediately, harness burned 300-600s, docker logs were
  only `ls`'ed, never printed); Docker-logs step now tails each log
  into the CI log; warning when a case requires a companion APK but
  its URL is unpinned.

## Per case
- squeezer-694 (51291997278) `seed gate: no squeezelite player`,
  LMS players count=0, player container Exited(1). Player had no
  server address (UDP discovery cannot cross compose bridge) and
  default ALSA output (no /dev/snd). Compose player env:
  `SQUEEZELITE_SERVER_PORT=lms:3483`, `SQUEEZELITE_AUDIO_DEVICE=null`,
  name/MAC/rates pinned. Harness `player_id()` polls 120s.
- kore-362 (51291989539) JSON-RPC 401, seeded songs []. kodi-headless
  default web creds are kodi/kodi; harness sent parity/PASS, and no
  music source/library seed existed. Compose: bind `./kodi:/config/.kodi`
  with pre-seeded `userdata/advancedsettings.xml` (webserver kodi/kodi)
  + `sources.xml` (/music), `./music:/music:ro`, PUID/PGID=1001.
  Harness: kodi/kodi auth (API + app setup), generates 5 tagged MP3s
  (ffmpeg), `AudioLibrary.Scan`, polls GetSongs >=5.
- jellyfin-565 (51291982099) + findroid-406 (51291967080)
  `fixture gate: item 'Parity Movie' not in library`; log shows the
  real cause first: `URL can't contain control characters ...
  SearchTerm=Parity Movie`. Also jf-media was an empty named volume
  with no library/fixture seed at all. Fix: quote SearchTerm (+ api.py
  encoding), `jellyfin_common.ensure_item()` generates the fixture
  into `cases/<case>/docker/media` bind (565: 20min + embedded
  subtitle stream, its HARD gate; 406: ~60min load-bearing runtime;
  1fps testsrc+silent audio), creates Movies library via
  `/Library/VirtualFolders`, refreshes, polls until indexed.
  Remaining gate: jellyfin-565 MPV companion URL still unpinned in
  case.json (workflow now warns; companion gate will fire after seed).
- etar-1904 (51291959661) + opentasks-829 (51291903927)
  `companion gate: COMPANION_APK=DAVx5 4.4.3.2-ose`. Root cause was
  the dispatched workflow never downloading the companion; locally
  case.json already pins DAVx5 (url+size) for both and the workflow
  downloads/verifies it and sets COMPANION_APK. No harness change
  needed; push workflow+cases together. Next gates are DAVx5 login/
  collection-enable UI labels on device.
- lissen-296 (51291896217) `no tap target step0` on Settings screen;
  submit tapped via rid "login" bounds [825,1455][972,1581] = Settings
  gear, Connect never tapped. Also ABS discover 401s: login token was
  discarded. Fix: capture `user.token/accessToken`, Bearer auth;
  generate 4 episode MP3s into `./podcasts` bind, create podcast
  library, scan, poll >=4 episodes, reset episode progress, check
  latest-episode isFinished from `/api/me/progress`; exact form setup
  (Server URL/Login/Password/Connect, lissen-337 pattern) with
  Settings-screen back-out guard. Remaining gate: mark-finished
  affordance in episode UI unverified.
- koharia-100 (51291887821) `komga claim gate: admin never created`,
  claim 401 x15. Claim POST carried Basic auth for the not-yet-existing
  admin, so Komga 401'd the claim itself. Fix: unauthenticated claim
  with X-Komga-Email/-Password headers (koharia-72 pattern); generate
  Book 1/2 CBZs (6pp) into `./media` bind, create/scan library, poll
  books, reset read-progress, check book2 page from readProgress.
- docspell-31 (51291863483) `setup gate: no server/user/pass field`,
  UI = [('Docspell Share', title)] only; /sec/* 403. The app is a
  share-target target-list with no login form, and no account/source
  was seeded. Fix: compose signup mode open; harness seeds collective/
  user via `/api/v1/open/signup`, login token (X-Docspell-Auth),
  creates upload Source (id in memory only), deletes prior Parity
  items; configures app target URL via FAB/menu (all clickable nodes
  dumped, FAB-corner tap), pushes seeded PDF to Download, shares via
  Files -> Docspell Share, polls item search (joex) for item name.
  Remaining gate: FAB/menu + share-chooser labels on device.
- vicu-98 (51289605672) + vicu-99 (51289613063) server not healthy
  /api/v1/info 300s; vikunja Exited(1) immediately. Image runs uid
  1000, fresh named volumes are root-owned -> sqlite/files permission
  denied. Compose: `user: "0:0"` (disposable CI only),
  VIKUNJA_SERVICE_SECRET made-up default, registration enabled.
- capy-983 (51289597304) /healthcheck refused 300s; db + miniflux
  Exited(1), only feed-fixture up. db bind `./db-data` contained
  `.gitkeep`, so initdb refused the non-empty PGDATA. Compose: named
  volume `capy-db`, pg_isready healthcheck, miniflux
  `depends_on: condition: service_healthy`.
- openhab-3530/1658/1107 (51289572245/51289580216/51289588383)
  server/item/sitemap not ready 600s, connection refused; openhab
  Exited(1) immediately. Old layout nested :ro binds
  (items/sitemaps/addons.cfg) inside named-volume /openhab/conf; the
  entrypoint chowns/populates conf+userdata and dies on read-only
  submounts. Compose now official layout: writable bind
  `./seed/conf:/openhab/conf` (items/sitemaps/services tree),
  `./seed/addons:/openhab/addons`, userdata named volume,
  USER_ID/GROUP_ID=1001 (runner), CRYPTO_POLICY=unlimited.
  Remaining gates: BasicUI add-on first-boot install, slider/setpoint
  UI labels per app version (already named in case.json).

## Not fixed / do not claim
- Nothing rerun: every fix above is code/compose-level, NOT PROVEN.
- jellyfin-565 MPV companion URL unpinned; lissen mark-finished
  affordance, docspell FAB/share labels, DAVx5 collection-enable,
  openHAB BasicUI/slider UI all still need an explore rerun to lock.
- Push order: workflow + harness + cases together, then explore
  rerun per case; verdicts only from buggy/fixed/website evidence.
