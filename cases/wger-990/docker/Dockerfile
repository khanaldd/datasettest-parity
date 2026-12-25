# wger-990 era server image.
# Upstream extras/docker/production/Dockerfile at wger commit
# f5f145037a02d1bb765355b072496d7d82eada02 (2025-11-10), with two
# pinning changes only:
#  1. wger source cloned at that exact commit (compose git context
#     cannot also pin the react bundle).
#  2. JS build follows upstream Nov-2025 npm flow (packageManager
#     npm@10.5.0; yarn install fails 51734758692), react-components
#     version pinned by package.json at that commit.
#  3. Editable install: non-editable excludes wger/settings_global.py
#     (hatchling/.gitignore), bootstrap fails, / 500 (51735670012;
#     same as wger-576).
# Base image pinned by digest (wger/base:latest 2026-12-01).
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
    && git checkout f5f145037a02d1bb765355b072496d7d82eada02 \
    && mkdir -p /root/src/wger/core/static
WORKDIR /root/src
RUN --mount=type=tmpfs,target=/root/.cargo \
    pip3 wheel \
      --no-cache-dir \
      --wheel-dir /wheels \
      --group docker . \
    && ln -s /usr/bin/sassc /usr/bin/sass
# Nov-2025 upstream switched yarn->npm and react bundle -> pinned
# @wger-project/react-components npm package (production Dockerfile
# at f5f14503); follow it exactly instead of building react source.
RUN npm ci --production \
    && npm run build:css:sass \
    && PACKAGE_NAME="@wger-project/react-components" \
    && PACKAGE_VERSION=$(node -p "require('./package.json').devDependencies['$PACKAGE_NAME']") \
    && TARBALL=$(npm pack ${PACKAGE_NAME}@${PACKAGE_VERSION}) \
    && mkdir -p node_modules/${PACKAGE_NAME} \
    && tar -xzf ${TARBALL} -C node_modules/${PACKAGE_NAME} --strip-components=1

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
