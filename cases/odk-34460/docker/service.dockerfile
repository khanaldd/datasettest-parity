# Central v1.5.4 service image, cloned at build (server submodule only).
# Disclosed fixture patches (seed.md):
#  1. config domain https://${DOMAIN}:${HTTPS_PORT} -> http://10.0.2.2:9915
#     so Collect form downloadUrl is reachable over plain http.
#  2. lib/worker/form.js Enketo server_url -> http://service:8383/v1/projects/{id}
#     so Enketo (container) can call back Central directly.
#  EOL: buster apt -> archive.debian.org; postgresql-client (buster pg11
#  client instead of pgdg 9.6); pm2 pinned 5.2.2 for node14.
FROM node:14.19.3
WORKDIR /usr/odk
RUN sed -i 's|deb.debian.org|archive.debian.org|g; s|security.debian.org|archive.debian.org|g' /etc/apt/sources.list \
 && sed -i '/buster-updates/d' /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && apt-get install -y cron gettext postgresql-client git
RUN git clone --depth 1 --branch v1.5.4 https://github.com/getodk/central.git /tmp/central \
 && cd /tmp/central && git submodule update --init --depth 1 server \
 && cp files/service/crontab /etc/cron.d/odk \
 && cp -r server/. /usr/odk/ \
 && cp files/service/scripts/. /usr/odk/ -r \
 && cp files/service/pm2.config.js /usr/odk/ \
 && mkdir -p /usr/share/odk && cp files/service/config.json.template /usr/share/odk/ \
 && cp files/service/odk-cmd /usr/bin/ && chmod +x /usr/bin/odk-cmd /usr/odk/*.sh \
 && sed -i 's|"domain": "https://${DOMAIN}:${HTTPS_PORT}"|"domain": "http://10.0.2.2:9915"|' /usr/share/odk/config.json.template \
 && grep -n '"domain"' /usr/share/odk/config.json.template \
 && sed -i 's|const path = `${env.domain}/v1/projects/${form.projectId}`;|const path = `http://service:8383/v1/projects/${form.projectId}`;|' /usr/odk/lib/worker/form.js \
 && sed -i 's|const path = `${env.domain}/v1/test/|const path = `http://service:8383/v1/test/|' /usr/odk/lib/worker/form.js \
 && grep -n "service:8383" /usr/odk/lib/worker/form.js \
 && rm -rf /tmp/central
RUN npm install --production && npm install pm2@5.2.2 -g && npm cache clean --force
EXPOSE 8383
