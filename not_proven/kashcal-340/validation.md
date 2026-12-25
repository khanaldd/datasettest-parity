# Validation — NOT_PROVEN (CONT8A re-attempt, verdict stands, evidence strengthened)

- Case: kashcal-340
- Latest full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51762229640
- Prior full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51458839321
- Counts (latest): {"buggy_wrong": "3/3", "fixed_right": "0/3", "website_right": true, "second_route_after": {"organizer": "mailto:/remote.php/dav/principals/users/organizer@example.com/"}}
- Verified honest steps: 11 post-sign-in (prior count; below tier A floor 12, demotion flag stands)

## Why the prior verdict was weak, and what changed
Prior seed set the account email on Nextcloud. With email set, NC
calendar-user-address-set is [mailto:organizer@example.com,
/remote.php/dav/principals/users/organizer@example.com/] and buggy
KashCal picks the mailto first, so buggy saved right 0/3 wrong.
Reporter shape was a principal-path ORGANIZER, i.e. an address-set
without mailto first. CONT8A seed: email-shaped login, account email
NOT set for app arms (address-set = principal path only, logged in
run); website arm seed sets email because NC Calendar hides the
attendees UI when no email is configured.

## Latest locked evidence (NC 33.0.0, run 51762229640)
Buggy wrong 3/3: ORGANIZER principal path stored on server.
Second route wrong: same principal path.
Fixed right 0/3: event saved on server with NO ORGANIZER at all
(fixed build rejects the principal path as email-shaped and degrades
organizer to null; server does not inject one).
Website right: ORGANIZER:mailto:organizer@example.com.
So no single NC33 config proves the case: email set => buggy right;
email unset => buggy wrong but fixed organizer absent.
NC 25.0.13 probe (website run 51771367145) also returns mailto-first
address-set with email set, so the older-NC path-first shape named
in the fix's regression test was not found at NC25 or NC33.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"organizer": null} | {"organizer": "mailto:/remote.php/dav/principals/users/organizer@example.com/"} |
| buggy-2 | {"organizer": null} | {"organizer": "mailto:/remote.php/dav/principals/users/organizer@example.com/"} |
| buggy-3 | {"organizer": null} | {"organizer": "mailto:/remote.php/dav/principals/users/organizer@example.com/"} |
| fixed-1 | {"organizer": null} | {"organizer": null} |
| fixed-2 | {"organizer": null} | {"organizer": null} |
| fixed-3 | {"organizer": null} | {"organizer": null} |
| second-route | {"organizer": null} | {"organizer": "mailto:/remote.php/dav/principals/users/organizer@example.com/"} |
| website | {"organizer": null} | {"organizer": "mailto:organizer@example.com"} |

Evidence: verdict.json + evidence/screenshots/ in this folder; full
artifact on run 51762229640.
