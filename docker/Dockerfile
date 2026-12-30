# Adapted from https://github.com/rizagp/inferzero/blob/main/docker/Dockerfile
# Copyright 2026 rizagp. Apache License 2.0; see ../LICENSE and NOTICE.
FROM ubuntu:24.04
ARG INFERZERO_RELEASE=2026.12.30.01
ENV DEBIAN_FRONTEND=noninteractive \
    HF_HUB_CACHE=/root/.cache/huggingface

RUN set -e; apt-get update; apt-get install -y --no-install-recommends ca-certificates curl; \
    fp=$(curl -fsSL https://api.launchpad.net/1.0/~kobuk-team/+archive/ubuntu/intel-graphics \
         | grep -o '"signing_key_fingerprint": *"[0-9A-F]*"' | grep -o '[0-9A-F]\{40\}'); \
    [ -n "$fp" ] || { echo "no signing key for the kobuk-team PPA"; exit 1; }; \
    mkdir -p /etc/apt/keyrings; \
    curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x$fp" -o /etc/apt/keyrings/kobuk-team.asc; \
    . /etc/os-release; \
    printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/kobuk-team/intel-graphics/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/kobuk-team.asc\n' \
      "$VERSION_CODENAME" > /etc/apt/sources.list.d/kobuk-team.sources; \
    apt-get update && apt-get install -y --no-install-recommends \
      intel-opencl-icd libze-intel-gpu1 libze1 ocl-icd-libopencl1 libgomp1 ffmpeg pciutils \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /opt
RUN set -e; \
    if [ "$INFERZERO_RELEASE" = "latest" ]; then api=https://api.github.com/repos/rizagp/inferzero/releases/latest; \
    else api=https://api.github.com/repos/rizagp/inferzero/releases/tags/$INFERZERO_RELEASE; fi; \
    url=$(curl -fsSL "$api" | grep -o '"browser_download_url": *"[^"]*linux-x64\.tar\.gz"' | grep -v 'kit-linux-x64' | head -1 | sed 's/.*"\(http[^"]*\)"/\1/'); \
    [ -n "$url" ] || { echo "no Linux package in release $INFERZERO_RELEASE"; exit 1; }; \
    curl -fsSL "$url" -o /tmp/iz.tar.gz && tar -xzf /tmp/iz.tar.gz -C /opt && rm /tmp/iz.tar.gz; \
    ln -s /opt/inferzero-*-linux-x64 /opt/inferzero

COPY entrypoint.sh /usr/local/bin/inferzero-entrypoint
RUN chmod +x /usr/local/bin/inferzero-entrypoint
WORKDIR /opt/inferzero
EXPOSE 8090
ENTRYPOINT ["/usr/local/bin/inferzero-entrypoint"]
