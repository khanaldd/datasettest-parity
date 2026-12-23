Seed: made-up root via GET /status isInit check then POST /init {newRoot:{username,password}} (success body is plain-text 'OK', not JSON; harness _parse tolerates text/JSON/empty and conn errors), login accepts user.token (2.33.1) or user.accessToken. Made-up admin/user, one audiobook with 12 short tracks/chapters (~5s each), progress reset before each run. Emulator http://10.0.2.2:12205. No real accounts/passwords in files.


Batch2 prep: port 12205 (127.0.0.1 host / 10.0.2.2 emulator), supersedes pack draft port. Local prep only, NOT run, NOT PROVEN. Made-up accounts only.
