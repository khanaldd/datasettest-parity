# wger-576 era server image.
# Upstream extras/docker/production/Dockerfile at wger commit
# fc05154c1a0ce1af8908694afc47f6366dfab9bc (2025-09-11), with two
# pinning changes only:
#  1. wger source cloned at that exact commit (compose git context
#     cannot also pin the react bundle).
#  2. react bundle built from pinned commit
#     6ae69bd75045e92dd28385c0e20ea184578fb80e (2025-09-11) instead
#     of upstream's unpinned react master.zip, which no longer
#     builds with yarn (packageManager npm) and is not era website.
# Base image pinned by digest (wger/base:latest 2026-12-01).
#  3. Editable install (-e, as upstream 2.3 Dockerfile): upstream
#     non-editable install at fc05154 excludes wger/settings_global.py
#     via .gitignore settings*.py in hatchling file selection, so
#     bootstrap fails ModuleNotFoundError and / returns 500
#     (runs 51731862122/51731871242/51733861566/51733872564).
FROM wger/base@sha256:789d2001dd7a7d4533b3ac6e7e7299b39b9531b364ac9a954e5811529db99b5c AS builder
ARG DEBIAN_FRONTEND=noninteractive
RUN wget -O- https://deb.nodesource.com/setup_22.x | bash - \
    && apt update \
    && apt install --no-install-recommends -y \
      build-essential \
      python3-dev \
      python3-wheel \
      pkg-config \
      libcairo2-dev \
      libjpeg8-dev \
      libwebp-dev \
      libpq-dev \
      rustc \
      sassc \
      cargo \
      unzip \
      git \
      ca-certificates \
      nodejs \
    && rm -rf /var/lib/apt/lists/* \
    && corepack enable
WORKDIR /root
RUN git clone --filter=blob:none https://github.com/wger-project/wger.git src \
    && cd src \
    && git checkout fc05154c1a0ce1af8908694afc47f6366dfab9bc \
    && mkdir -p /root/src/wger/core/static
WORKDIR /root/src
RUN --mount=type=tmpfs,target=/root/.cargo \
    pip3 wheel \
      --no-cache-dir \
      --wheel-dir /wheels \
      --group docker . \
    && ln -s /usr/bin/sassc /usr/bin/sass
RUN yarn install \
    && yarn build:css:sass \
    && cd .. \
    && wget https://github.com/wger-project/react/archive/6ae69bd75045e92dd28385c0e20ea184578fb80e.zip \
    && unzip 6ae69bd75045e92dd28385c0e20ea184578fb80e.zip \
    && cd react-6ae69bd75045e92dd28385c0e20ea184578fb80e \
    && yarn config set --home enableTelemetry 0 \
    && yarn config set nodeLinker node-modules \
    && yarn install \
    && WGER_STATIC_FOLDER="/root/src/wger/core/static/react" yarn build \
    && rm -rf /root/src/node_modules

FROM wger/base@sha256:789d2001dd7a7d4533b3ac6e7e7299b39b9531b364ac9a954e5811529db99b5c AS final
LABEL org.opencontainers.image.authors="wger team <hello@wger.de>"
ENV PATH="/home/wger/.local/bin:$PATH"
WORKDIR /home/wger/src
EXPOSE 8000
COPY --chown=wger:wger --from=builder /root/src /home/wger/src
RUN cp extras/docker/production/settings.py /home/wger/src/settings.py \
    && cp extras/docker/production/settings.py /tmp/settings.py \
    && cp extras/docker/production/entrypoint.sh /home/wger/entrypoint.sh \
    && cp extras/docker/production/celery/start-beat /start-beat \
    && cp extras/docker/production/celery/start-worker /start-worker \
    && cp extras/docker/production/celery/start-flower /start-flower \
    && chmod +x /home/wger/entrypoint.sh /start-beat /start-worker /start-flower \
    && chown -R wger:wger /home/wger/src
USER wger
RUN --mount=type=bind,from=builder,source=/wheels,target=/wheels \
    pip3 install --break-system-packages --no-cache-dir --user /wheels/* \
    && pip3 install --break-system-packages --user -e . \
    && mkdir -p ~/media ~/static ~/beat ~/db \
    && cd wger \
    && django-admin compilemessages
CMD ["/home/wger/entrypoint.sh"]
