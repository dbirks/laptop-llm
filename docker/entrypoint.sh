#!/usr/bin/env bash
# Adapted from https://github.com/rizagp/inferzero/blob/main/docker/entrypoint.sh
# Copyright 2026 rizagp. Apache License 2.0; see ../LICENSE and NOTICE.
set -eu
cd /opt/inferzero
./zero-launcher.sh --check || true
opts=()
[ -z "${MODE:-}" ] || opts+=(--mode "$MODE")
OPTIONS=${OPTIONS:-}
for o in ${OPTIONS//,/ }; do
  case "$o" in
    *=off) opts+=(--no-opt "${o%=off}");;
    *=default) opts+=(--default-opt "${o%=default}");;
    *) opts+=(--opt "$o");;
  esac
done
# The published host port is restricted to 127.0.0.1 by compose.yaml.
# shellcheck disable=SC2086
./zero-launcher.sh --model "${MODEL:-4b}" --host 0.0.0.0 --port "${PORT:-8090}" --gpus "${GPUS:-1}" \
  --no-browser --yes --no-saved-options ${opts[@]+"${opts[@]}"} -- ${SERVER_ARGS:-} &
pid=$!
trap 'kill -TERM $pid 2>/dev/null' INT TERM
rc=0
wait "$pid" || rc=$?
if kill -0 "$pid" 2>/dev/null; then rc=0; wait "$pid" || rc=$?; fi
trap - INT TERM
if [ "$rc" = 3 ] || [ "$rc" = 4 ]; then
  if [ -f "${ARC_DATA_DIR:-$HOME/.inferzero}/gpu_hang.txt" ]; then
    echo "inferzero: the GPU hung or was lost (exit $rc): restart the host before using the GPU again; the container waits" >&2
  else
    echo "inferzero: stopped (exit $rc, the reason is above); the container waits instead of starting again" >&2
  fi
  trap 'exit 0' INT TERM
  while :; do sleep 3600 & wait $! || true; done
fi
exit "$rc"
