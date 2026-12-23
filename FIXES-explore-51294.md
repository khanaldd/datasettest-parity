# Explore fixes — 51294* runs (27 evidence dirs, no 51293* found locally)

Local edits only in `~/workspace/parity-prove-github`. Nothing pushed,
dispatched, downloaded, or rerun. **No case is proven by this round** —
every fix below still needs a CI explore rerun, then buggy×3/fixed×3/
website/second-route evidence before any proven claim.

## ⚠️ Push workflow + harness + cases together

etar-1904 (51294115643), opentasks-829 (51294124739) and jellyfin-565
(51294099558) hit companion gates and their logs show no companion
download step, while local `workflow-generic.yml` and
`.github/workflows/prove.yml` (identical) already download
`companion_apk.url` from case.json. The dispatched runs evidently used
an older workflow. **Push the workflow files together with harness and
cases before rerunning**, or DAVx5/Files companion cases will gate
again identically. etar/opentasks case.json already pin DAVx5
4.4.3.2-ose (16,308,448 bytes); no harness change was needed there.

## Shared harness / workflow

- **Workflow compose pull retry** (immich-8670, 51294209687): GHCR pull
  died `toomanyrequests` before any container started — transient
  registry rate limit, not an app failure. Workflow now runs
  `docker compose pull` separately, 3 attempts with 30s/60s backoff,
  then `up -d`. Immich app flow itself remains untested.
- **common.py `setup_server_login`**: advance/onboarding labels now try
  "Sign in with password" / "Username and password" before "Sign in"
  (vicu-98, 51294159129: loop tapped the "Sign in" title instead of the
  password card). Credential-advance loop runs 10 steps and waits 5s on
  an empty probe UI instead of breaking to the credential gate
  (nextcloud-5416, 51294268007: WebView SSO still loading, probe `[]`).
- **openhab_common.py `setup_server`**: dismisses immersive "Got it"
  cling (openhab-3530, 51294183965); taps exact "Local" row in Settings
  Connection list (openhab-1658 51294192614 / openhab-1107 51294201438);
  never taps the demo-mode row itself — only a checked toggle or exact
  "TURN OFF DEMO MODE" (old code could tap "TURN ON DEMO MODE");
  stuck-in-Settings recovery scrolls up to Connection before scrolling
  down/back.

## Per case

| Case (run) | Failure | Fix | Remaining gate |
|---|---|---|---|
| waterfly-779 (51294343398) | PAT POST 500 "Personal access client not found" | On PAT failure, `docker compose exec -T app php artisan passport:keys` + `passport:client --personal --no-interaction` (stdout suppressed, may print client secret), refresh CSRF, retry PAT | App PAT entry / transaction flow untested |
| shiori-53 (51294336132) | Legacy `/api/accounts` HTML 200, account never created; app HTTP 400; Firefox missing | Create via `POST /api/v1/accounts` `{username,password,owner:true}` + Bearer; parity-login failure now raises named seed gate; missing Firefox raises companion gate instead of launching absent app | **Firefox companion APK URL/size unverified — not pinned, do not guess**; share flow untested |
| piwigo-139 (51294318982) | Server on web installer, all ws.php HTML; app never foregrounded | Seed runs `/install.php` POST (db host `db`, db/user `piwigo`, DB password = PARITY_PASS per compose, admin parity/PASS), verifies `pwg.session.login` JSON ok, ensures "Parity Album" + tags parity-tag-1/2/3 via API; login failure raises seed gate | App launch failure root cause unknown until rerun against installed server |
| piwigo-166 (51294326482) | Same uninstalled server; stuck on login | Same installer/seed as 139 | EXIF fixture still placeholder JPEG — replace with DateTimeOriginal+GPS+camera fixture; metadata-upload setting gate remains |
| nextcloud-talk-5420 (51294304240) | App server test HTTP 400 (10.0.2.2 untrusted) | Compose: added `SQLITE_DATABASE: nextcloud` so entrypoint auto-installs with admin + trusted domains (no DB env = no auto-install = trusted domains never applied) | Talk room/chat flow untested |
| nextcloud-notes-1104 (51294285431) | "Nextcloud Files App is not installed" dialog | Pinned Files companion 3.10.1 in case.json (URL/size copied from nextcloud-5416 buggy pin, era mismatch noted in case.json); harness raises named companion gate if companion login unavailable; compose `SQLITE_DATABASE` added | Notes server app 3.6.4 occ-verify gate; companion era mismatch |
| nextcloud-notes-1205 (51294294699) | Same Files dialog | Same companion pin + gate + `SQLITE_DATABASE` | Files 3.16.0 era pin unverified — 3.10.1 used as functional SSO companion, mismatch explicit; Notes 4.0.4 occ-verify |
| nextcloud-deck-204 (51294277416) | Same Files dialog | Same companion pin + named gate (compose already had SQLite) | Deck server 0.6.4 tarball/occ + TZ=UTC gates remain |
| nextcloud-5416 (51294268007) | Empty WebView probe broke advance loop | common.py empty-UI wait + more advance steps (above) | WebView Log in / Grant access chain untested |
| lespas-40 (51294259612) | https:// prefix field, full URL typed into it, no advance | Custom `lespas_setup`: tap prefix to toggle HTTP, type host:port only, scheme-duplication check, IME/next submit, Nextcloud WebView login/grant chain; compose `SQLITE_DATABASE` added | Prefix-toggle node shape + remote-root seed gate untested |
| kitshn-338 (51294242264) | Token auth 400, no user/space; app "Login failed" | Seed via `docker compose exec web python manage.py shell`: groups, made-up superuser, space via Tandoor's `create_space_for_user` helper (credentials via container env, not printed); token retry, named seed gate; arm raises if "Login failed" still shown | Helper verified from upstream sources, not on pinned 2.5.3 image; Postgres patch/digest pin still a pack blocker; shopping flow untested |
| k9-954 (51294232640) / k9-1250 (51294225063) | IMAP seed `EOF` before app setup | Dovecot 2.4 image: IMAP listener is 31143 not 143, passdb reads `USER_PASSWORD` env. Compose remapped host port→31143, `USER_PASSWORD=${PARITY_PASS:-…}`, mounted `dovecot-99-parity.conf` drop-in (plain auth, ssl=no), Roundcube port→31143. Harness `_imap` retries 12× with greeting evidence + named gate | Dovecot 2.4 config layout/auth unverified until rerun; K-9 account setup untested |
| immich-8670 (51294209687) | GHCR `toomanyrequests` on pull | Workflow pull retry (above) | Everything downstream untested |
| openhab-3530/1658/1107 | See shared | See shared | Slider/setpoint labels, sitemap selection untested |
| capy-983 (51294174980) | Reader API login 401 (Miniflux GR integration off by default, separate credentials) | Seed enables Google Reader integration via web form (field names parsed from `/settings/integrations`, not guessed; login form likewise), verifies `POST /accounts/ClientLogin` returns Auth= (body never printed), raises seed gate otherwise; arm raises setup gate on 401 instead of tapping drawer on login screen | Form field names on pinned Miniflux 2.2.6 unverified until rerun; drawer/category/feed/Unread navigation still must genuinely occur (tier A gate) |
| vicu-98 (51294159129) | Tapped "Sign in" title, not password card; `/tasks/all?per_page=100` 400 | common.py label order (above); `vicu_common.tasks` tries `/tasks/all`, `/tasks`, `/projects/{id}/tasks`, prints codes, uses first 200 list | Exact Vikunja tasks route still to confirm from rerun log |
| docspell-31 (51294149946) | Signup POST 404 | `POST /api/v1/open/signup/register` with `{collectiveName, login, password}` | Share FAB/menu target + share-chooser labels untested |
| koharia-100 (51294141394) | Claim 200, then `/api/v1/users/me` 404 loop → "already claimed" | Current-user check is `/api/v2/users/me`; claim 200/400 → verify v2 me, stop re-claiming. Same endpoint fixed in sibling prove_koharia72.py (outside listed cases, noted) | Library/CBZ/long-strip flow untested |
| lissen-296 (51294132979) | "Podcasts" substring-matched library title, opened picker sheet | Custom task: exact "Parity Podcast" item, long-press each Parity Episode 4→1, tap exact mark-finished label or raise named gate with menu UI, back, reopen podcast (bug step), open latest episode | Mark-finished affordance unverified until rerun |
| opentasks-829 (51294124739) / etar-1904 (51294115643) | DAVx5 companion gate | No code change — companion already pinned; workflow push-together warning above | DAVx5 login/collection-enable labels; Etar date/time picker |
| jellyfin-565 (51294099558) | MPV companion gate | case.json companion note added (is.xyz.mpv, versionCode 4029, 17,641,685 bytes corroborated) | **Exact official MPV asset URL unverified — not pinned, do not guess**; 20-min subtitle fixture hard gate remains |
| kore-362 (51294091389) | Full URL typed as address, field check hit WoL port | Custom `kore_setup`: name Parity, address 10.0.2.2, port 12807, kodi/kodi, tap TEST, gate if still on manual config, finish labels | Post-TEST flow untested |
| squeezer-694 (51294083700) | Full URL rejected "valid address", parity creds filled though LMS auth off | Custom `squeezer_setup`: `10.0.2.2:12805`, blank user/pass, CONNECT, permission dismiss, gates on validation/disconnected screen | host:port acceptance untested; alarm picker untested |

## Files changed (root canonical; 42 batch copies synced)

- Workflow: `workflow-generic.yml`, `.github/workflows/prove.yml`
- Shared: `harness/common.py`, `harness/openhab_common.py`,
  `harness/vicu_common.py`
- Harness: prove_waterfly779, prove_shiori53, prove_piwigo139,
  prove_piwigo166, prove_nextcloudnotes1104, prove_nextcloudnotes1205,
  prove_nextclouddeck204, prove_lespas40, prove_kitshn338,
  prove_k9954, prove_k91250, prove_capy983, prove_docspell31,
  prove_koharia100, prove_koharia72 (sibling), prove_lissen296,
  prove_kore362, prove_squeezer694
- Compose: nextcloud-talk-5420, nextcloud-notes-1104,
  nextcloud-notes-1205, lespas-40 (SQLITE_DATABASE); k9-954, k9-1250
  (+ new `docker/dovecot-99-parity.conf` in each)
- case.json: nextcloud-notes-1104, nextcloud-notes-1205,
  nextcloud-deck-204 (Files companion pin); shiori-53, jellyfin-565
  (companion-required notes, URL deliberately unpinned)
- Batch copies synced where the same relative path exists:
  batch-misc, batch-openhab, batch2–batch9 (42 files). Note batch
  `common.py` copies were overwritten with root canonical common.py.

## Validation performed (local only)

- `python3 -m py_compile harness/*.py` and `batch*/harness/*.py`: OK
- JSON parse of 5 touched case.json files: OK
- YAML parse of both workflows + all `cases/*/docker/compose.yml`: OK
- Unit check: Capy `_form_fields` parses action/hidden/checkbox fields;
  common.py advance-label order; workflow pull-loop `bash -n`: OK
- Secret scan of harness print statements: no Authorization/token
  values printed; made-up defaults only
- **Not run**: no CI dispatch, no emulator, no Docker, no APK download,
  nothing pushed. All fixes are explore-rerun candidates, NOT PROVEN.
