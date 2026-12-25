# Enketo from Central v1.5.4 pin (enketo-express 4.1.2) + central config.
# EOL: buster apt -> archive.debian.org for gettext-base.
FROM node:14.19.3 AS src
RUN git clone --depth 1 --branch v1.5.4 https://github.com/getodk/central.git /tmp/central
FROM ghcr.io/enketo/enketo-express:4.1.2
ENV ENKETO_SRC_DIR=/srv/src/enketo_express
WORKDIR ${ENKETO_SRC_DIR}
COPY --from=src /tmp/central/files/enketo/config.json.template ${ENKETO_SRC_DIR}/config/config.json.template
COPY --from=src /tmp/central/files/enketo/config.json.template ${ENKETO_SRC_DIR}/config/config.json
COPY --from=src /tmp/central/files/enketo/start-enketo.sh ${ENKETO_SRC_DIR}/start-enketo.sh
RUN sed -i 's|"server url": "${DOMAIN}"|"server url": "service:8383"|' ${ENKETO_SRC_DIR}/config/config.json.template ${ENKETO_SRC_DIR}/config/config.json \
 && grep -n "server url" ${ENKETO_SRC_DIR}/config/config.json.template
RUN sed -i 's|deb.debian.org|archive.debian.org|g; s|security.debian.org|archive.debian.org|g' /etc/apt/sources.list; \
    sed -i '/buster-updates/d' /etc/apt/sources.list; \
    apt-get -o Acquire::Check-Valid-Until=false update && apt-get install -y gettext-base
EXPOSE 8005
CMD ./start-enketo.sh
