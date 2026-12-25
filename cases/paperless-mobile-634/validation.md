# Validation — NOT PROVEN (missing-save class, exact evidence)

- Case: paperless-mobile-634 (parent-directed attempt despite REJECT label)
- Date (UTC): 2026-12-25
- Buggy v4.4.0 x86_64 (105592067 B, sha256 deba8a45...), fixed v4.5.0
  x86_64 (105592487 B, sha256 2bce2f2c...), Paperless-ngx 2.20.13 docker.
- Seed: doc 'Harbour crane invoice', correspondent/type unset,
  Status select custom field = Unpaid (option id status-unpaid).
- Task: search doc, Edit, title 'Harbour crane invoice March',
  correspondent Harbour Cranes Ltd, type Invoice, Status Paid, Save.

| arm | run | before (API) | after (API) |
|---|---|---|---|
| website | https://github.com/khanaldd/datasettest-parity/actions/runs/51717318819 | title=Harbour crane invoice, corr=null, type=null, status=Unpaid(id) | title=...March, corr=Harbour Cranes Ltd, type=Invoice, status=Paid(id) raw=status-paid |
| buggy explore v4.4.0 | https://github.com/khanaldd/datasettest-parity/actions/runs/51720713891 | same seed | IDENTICAL to seed: title unchanged, corr=null, type=null, status=Unpaid(id) raw=status-unpaid |
| fixed explore v4.5.0 | https://github.com/khanaldd/datasettest-parity/actions/runs/51722171134 | same seed | title=...March, corr=Harbour Cranes Ltd, type=Invoice, status=Paid(id) |

Buggy mechanism: form showed Status=Paid before Save; after Save the app
stayed on Edit Document and the server logged
`[WARNING] [django.request] Bad Request: /api/documents/1/` — the whole
PATCH (label 'Paid' sent instead of option id, PR #635) was rejected and
NOTHING saved, including title/correspondent/type. That is a missing-save /
save-failure bug, not wrong saved data, so it fails the proven-dataset
class gate exactly as the REJECT label predicted. No full 3/3 set was run:
repeating a rejected PATCH cannot create wrong stored data, and an
intermediate-save route would manufacture the class artificially.
NOT counted as proven; not in proved_dataset/ or main_dataset/.
