Seed via API: correspondent 'Harbour Cranes Ltd', document type 'Invoice',
select custom field 'Status' with options Paid/Unpaid (explicit option ids
requested; actual ids read back from API and used for reset/check); one
document titled 'Harbour crane invoice' (upload small PDF, wait consume)
with NO correspondent, NO document type, Status=Unpaid, so the task changes
Status Unpaid->Paid (report: changing select value faults) and sets the
other fields. Reset to this state before every arm. Made-up account only.
Server paperlessngx/paperless-ngx:2.20.13 + postgres:16.13 + redis:7.4.8.
