# syntax=docker/dockerfile:1
ARG PYTHON_IMAGE=python:3.13-slim-bookworm
ARG NGINX_IMAGE=nginx:stable-alpine

FROM ${PYTHON_IMAGE} AS dependencies
WORKDIR /build
COPY requirements.lock ./
RUN python -m venv --without-pip /opt/venv
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip --python /opt/venv install \
    --require-hashes --only-binary=:all: -r requirements.lock
COPY app/static /opt/assets/app
COPY deploy/collect_assets.py ./
RUN /opt/venv/bin/python collect_assets.py

FROM ${PYTHON_IMAGE} AS application
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PATERA_IMPORT=app:App PATERA_HOST=0.0.0.0 PATERA_PORT=8000 \
    PATERA_DEBUG=false PATERA_STARTUP_BANNER=false \
    PATERA_LOG_FILES__ENABLED=false
RUN groupadd --gid 10001 patera \
    && useradd --uid 10001 --gid patera --no-create-home patera \
    && mkdir -p /var/lib/patera \
    && chown patera:patera /var/lib/patera
WORKDIR /srv/app
COPY --from=dependencies /opt/venv /opt/venv
COPY app ./app
COPY deploy/healthcheck.py /usr/local/bin/healthcheck.py
USER 10001:10001
EXPOSE 8000
CMD ["patera", "prod"]

FROM ${NGINX_IMAGE} AS proxy
COPY deploy/nginx.conf /etc/nginx/nginx.conf
COPY deploy/site.http.conf /etc/nginx/conf.d/site.conf
COPY deploy/locations.conf /etc/nginx/locations.conf
COPY --from=dependencies /opt/assets/app /srv/static
COPY --from=dependencies /opt/assets/admin /srv/admin
USER nginx
EXPOSE 8080 8443
ENTRYPOINT ["nginx"]
CMD ["-g", "daemon off;"]
