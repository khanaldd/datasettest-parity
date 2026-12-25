# odk-34460 seed / fixture disclosure
Central v1.5.4 cloned at image build (service+enketo dockerfiles),
server submodule at the v1.5.4 pin. SSL_TYPE=upstream equivalent:
plain-http nginx 127.0.0.1:9915:80, DOMAIN=10.0.2.2, HTTP_PORT=9915.
Slim nginx replicates upstream locations (/- enketo, /v1 service);
frontend/certbot/lua-inflate omitted (not used by Collect/Enketo arms).
Mail replaced by smtpd sink; redis conf files replaced by --port flags.
Two fixture patches:
1. service config domain https://${DOMAIN}:${HTTPS_PORT} ->
   http://10.0.2.2:9915 (Collect downloadUrl reachable).
2. lib/worker/form.js Enketo callback server_url ->
   http://service:8383/v1/projects/{id} (Enketo container callback).
EOL build patches: buster apt -> archive.debian.org, buster
postgresql-client instead of pgdg 9.6, pm2 pinned 5.2.2 (node14).
Seed (harness, not agent steps): odk-cmd user-create/promote made-up
admin, POST project, POST form XLSX ?publish=true mirroring reported
structure (group1 visit/site/staff/beneficiaries/waiting/complaint
required; group2 eight select_one ratings, calculation
if(once(${beneficiaries}=0),'no_info',null), trigger ${beneficiaries},
choices no_info/good), app-user + assignment, public-link.
Website arm: Enketo public link /-/{enketoId}?st={token}.
Check: newest submission XML rating values via Central REST.

Updates during proving (final fixture):
- Enketo config "server url" -> service:8383 (worker creation hung
  otherwise); Enketo extra_hosts 10.0.2.2:host-gateway; seed adds
  10.0.2.2/32 alias on runner lo so Enketo can fetch the
  http://10.0.2.2:9915 downloadUrl; nginx published 9915:80 all
  interfaces on the disposable runner.
- Seed/readback API direct to service 127.0.0.1:9916 (harness only);
  Collect/Enketo public route stays 9915.
- Final form: groups field-list; group1 six required fields incl.
  beneficiaries; group2 eight OPTIONAL rating select_one fields, all
  with calculation+trigger above. Task accepts the dynamic default
  (no manual rating selection). See validation.md for variants tested.
