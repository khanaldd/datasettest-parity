# Parity prove batch7 (LOCAL PREP ONLY — not run, not pushed, NOT PROVEN)

10 READY-B cases from parity-new-bugs-merged/INDEX.md (82 ready: 27A+55B),
excluding all 47 in ../cases/ (35 READY remained; these 10 chosen for
diverse/tractable servers, exact APK URLs where pack had them). Ports
12700–12709. No verdict.py in this batch (per instruction: harness, no verdict).

| Case | Tier | Port | Server | Wrong -> Right |
|---|---|---:|---|---|
| invoiceninja-596 | B | 12700 | invoiceninja/invoiceninja:5.7.6 + mariadb:11.4 | {'invoice_currency_id': 'empty/null'} -> {'invoice_currency_id': 'USD currency id (non-empty)'} |
| docspell-31 | B | 12701 | docspell/restserver+joex:v0.34.0 digest + postgres:14.2 + solr:8.11.1 | {'item_name': 'document-id-derived (numeric/primary:)'} -> {'item_name': 'seeded filename.pdf'} |
| wger-990 | B | 12702 | wger/server:2.4 digest + pg/redis/nginx | {'rir': 0} -> {'rir': None} |
| koharia-100 | B | 12703 | gotson/komga:1.27.1 digest | {'book2_readProgress': 'absent/page 0-1'} -> {'book2_readProgress_page': 4} |
| lissen-296 | B | 12704 | advplyr/audiobookshelf:2.37.1 digest | {'latest_episode_isFinished': False} -> {'latest_episode_isFinished': True} |
| kitshn-352 | B | 12705 | vabene1111/recipes:2.6.4 + postgres:16.4-alpine | {'shopping_entries_include': ['salt', 'water']} -> {'shopping_entries_exclude': ['salt', 'water']} |
| readyou-562 | B | 12706 | freshrss/freshrss:1.23.1 + nginx feed-fixture | {'A': 'unread (inverted)', 'B': 'read', 'C': 'unread'} -> {'A': 'read', 'B': 'read', 'C': 'unread'} |
| tasks-1407 | B | 12707 | nextcloud:31.0.9-apache + postgres:16.4-alpine + Tasks web gate | {'copied_subtasks_RELATED_TO': 'absent'} -> {'copied_subtasks_RELATED_TO': 'copied parent UID'} |
| opentasks-829 | B | 12708 | nextcloud:31.0.8-apache digest + Tasks web gate | {'task_in': ['List 1', 'List 2']} -> {'task_in': ['List 2']} |
| owncloud-1842 | B | 12709 | owncloud/server:9.1.1 | {'share_password_auth': 'Hello accepted, Hello&World rejected'} -> {'share_password_auth': 'Hello&World accepted, Hello rejected'} |

Pattern: batch6 (case.json compose/health/app_script/web_script repo-root
relative under batch7/). Arms: MODE=explore one buggy arm + website
seed/login/DOM dumps; full = buggy x3, fixed x3, second-route (buggy, alt
scroll-first route), website x1. Every screen/step dumps UI/DOM + screenshot
to EVIDENCE_DIR; `*-before-save` / `*-after-save` on every save (app + web).
API seed/check discovery in each prove_ script (reset same object each arm
per docker/seed.md, raw responses printed, seed gates named). Made-up
accounts only (common.py defaults / env override); tokens in memory, never
printed. Companion: opentasks-829 DAVx5 via COMPANION_APK. All harness .py
compile (py_compile); nothing executed.

Explore-lock risks (named, not hidden):
- invoiceninja-596: ['Expenses', 'Recurring', 'New recurring expense', 'Convert currency', 'US Dollar', 'Save']
- docspell-31: ['Upload', 'Parity Docspell 31.pdf', 'Save']
- wger-990: ['Routine', 'Add entry', 'Save']
- koharia-100: ['Parity Series', 'Book 1', 'Read', 'Book 2']
- lissen-296: ['Parity Podcast', 'Mark as finished']
- kitshn-352: ['Parity Stew', 'Add to shopping list', 'Confirm', 'Add']
- readyou-562: ['Parity', 'Mark as read']
- tasks-1407: ['List 1', 'Parity parent', 'Duplicate', 'List 2']
- opentasks-829: ['List 1', 'Parity task', 'Move', 'List 2']
- owncloud-1842: ['parity-share-1842.txt', 'Share', 'Public link', 'Password', 'Save']
Nothing downloaded/run/emulated/Docker-started/posted/pushed in prep.
Secret scan: see SECRET-SCAN.md.
