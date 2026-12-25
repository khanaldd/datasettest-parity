# invoiceninja-596 — NOT_PROVEN

Issue: https://github.com/invoiceninja/admin-portal/issues/596 (convert-currency
field on recurring expense; reporter: delete default currency, re-add
"US Dollar", generated expense has empty convert currency).
Fix commit 50a3e6425192796472028d88c895d8d0afe7ebc9 (app only).
Buggy APK 5.0.123 (vc123), fixed APK 5.0.125 (vc125), F-Droid archive,
package com.invoiceninja.app. Check field: recurring_expense
`invoice_currency_id`, right = USD, wrong = empty.

## Setup deviations (disclosed)

- Server pin 5.10.4, not reported 5.7.6: 5.7.6 docker root serves
  Flutter-web (shares buggy code, website run 51733819991); React UI
  white-screens on 5.7.x upstream. 5.10.4 root serves React (663-proven).
  App APKs unchanged.
- Company currency seeded EUR via API so the convert-currency default
  (Euro) differs from the target (US Dollar); USD company would mask it.
- No generated expense exists immediately after save
  (`raw expenses120 []` in explore logs), so the check is on the saved
  recurring expense, as packed.

## Locked full run

Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51752270768
(artifact evidence-invoiceninja-596-full-51752270768)

| arm | route | after invoice_currency_kind |
|---|---|---|
| buggy-1..3 | reporter delete-default + picker US Dollar | USD, USD, USD (wrong 0/3) |
| fixed-1..3 | same | USD, USD, USD (right 3/3) |
| second-route | direct picker, no delete | USD |
| website | React: vendor+USD client+amount 120+should-be-invoiced+convert on | empty (website_right false) |

Earlier full run 51747919659: buggy USD 3/3, fixed-1 USD, then harness
typing flake ("US Dolar") killed fixed-2 — harness failure, not a verdict;
rerun above with filter-typing verification completed all arms.

## Why not proven

1. Bug did not reproduce: buggy 5.0.123 picker (direct and
   delete+reselect) saves invoice_currency_id=USD in all locked runs.
   The picker already existed pre-fix; the fix mainly clears the field
   on null selection, a different task than the reporter's.
2. Website oracle cannot produce the right value: React recurring-expense
   form exposes no invoice-currency picker (convert toggle reveals no
   extra inputs, even with USD client + should-be-invoiced); every
   website variant saved invoice_currency_id empty. This is an
   oracle/field mismatch, not a harness failure — website saves succeed.

## Verified steps (primary route, incl. login, excl. seed/API)

18: Self-Hosted, email, password, URL, Login, drawer, Recurring
Expenses, FAB, Vendor field, Parity Vendor, Amount 120, Settings tab,
Convert Currency on, X-clear Euro, Currency field, type "US Dollar",
tap US Dollar option, Save. (Ranked 15-17; honest recount 18.
Second/direct route 17. Welcome CLOSE excluded, as in invoiceninja-663.)

APK sha256 (from run artifact): buggy
2c343e3a8487740443bfbcc93e46c4d5da9a3801362a05783d80ff61176ea965,
fixed 6a5249c8f8199334368da07db73b12c8c913384c299fb71d868d029a84c4ff72.
