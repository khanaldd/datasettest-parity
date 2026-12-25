# Validation — PROVEN

- Case: connectyou-104
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51752287182
- Artifact: evidence-connectyou-104-full-51752287182 (id 17839466673)
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null}}
- Bug: ConnectYou v2.3 (com.bnyro.contacts, versionCode 14) saves a new contact created with the DAVx5 account selected under account_name = account_type (`at.bitfire.davdroid.address_book` in the buggy-1 raw_contacts row), so it never syncs to the CardDAV server — contact absent from every server address book 3/3. Fixed v2.4 (versionCode 15, a8bbb938a4) and the Nextcloud Contacts website save it present with fn=Connect104, tel=5550104104, email=parity104@example.com, address=104 Parity Street, note=Note 104 (3/3 + website). Second route (buggy, reopen contact, edit-editor plain re-save; no account selector in edit editor) still absent.
- Verified steps: 25 agent actions incl. DAVx5 login/onboarding on the buggy-1 journey, from the full-run log step list (field tap+type counted as one typing action): DAVx5 Next, Next, Next, Next (first-run onboarding), Add account, Continue (Generic login / Login with URL and user name preselected), type Base URL, type User name, type Password, Login, Finish, CardDAV tab, Synchronize now (13); ConnectYou tap +, type First name Parity, type Last Name Connect104, type Phone, type E-mail, type Address, type Note, tap Account type, select `Contacts (parity) #1` row, Save, open DAVx5, Synchronize now (12). Floor 21 excluding the 4 onboarding Next taps. Above-15 either way. Contacts collection switch was already checked=true in the log, so no enable tap is counted. Excluded as harness seeding/verification, not agent journey steps: seed-contact server PUT/pull, picker reopen + re-pick before save, pre-sync/resync/confirm-sync polls, CardDAV API checks.
- Server: Nextcloud 26.0.2-apache (docker/compose.yml, port 11020) + Contacts app; companion DAVx5-ose 4.4.3.2-ose both arms (sync plumbing only).
- APKs: buggy 1,926,207 B sha256 f2758751795ebc91b7977a6a12eb21e610b03a4445e4b6df6a857f849ac69c2c; fixed 1,935,576 B sha256 9b1b50c6a6ec15b64b2e95436dcf6ad789eabf35552bc982c90d98caf185999e; same signer O=Bnyro (evidence/buggy-badging.txt, fixed-badging.txt, *-signer.txt). apk/before.apk + apk/after.apk + apk/companion.apk in main_dataset and 10-or-above-steps copies via publish-apks workflow.

| run | before (CardDAV) | after (CardDAV) |
|---|---|---|
| buggy-1 | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} |
| buggy-2 | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} |
| buggy-3 | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} |
| fixed-1 | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": true, "fn": "Connect104", "tel": "5550104104", "email": "parity104@example.com", "address": "104 Parity Street", "note": "Note 104"} |
| fixed-2 | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": true, "fn": "Connect104", "tel": "5550104104", "email": "parity104@example.com", "address": "104 Parity Street", "note": "Note 104"} |
| fixed-3 | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": true, "fn": "Connect104", "tel": "5550104104", "email": "parity104@example.com", "address": "104 Parity Street", "note": "Note 104"} |
| second-route | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} |
| website | {"present": false, "fn": null, "tel": null, "email": null, "address": null, "note": null} | {"present": true, "fn": "Connect104", "tel": "5550104104", "email": "parity104@example.com", "address": "104 Parity Street", "note": "Note 104"} |

Evidence: verdict.json in this folder; evidence jsons/txts + screenshots in evidence/; full UI dumps/screenshots in the workflow artifact linked from the run.
