#!/usr/bin/env bash
# General environment (lerobot-train, scripts/store.py, hf, pytest) in a container.
# Use it where `make install-gen` cannot run on the host (no gcc/ffmpeg, no sudo).
#
#   group/docker/run_gen.sh                       # interactive shell, venv active
#   group/docker/run_gen.sh uv run pytest ...     # run one command
#   group/docker/run_gen.sh --build               # (re)build the image first
#
# The venv (uv.lock) lives in a named volume and is synced at every start
# (a no-op when nothing changed). HF token and W&B login are kept in the
# home volume: run `hf auth login` and `wandb login` once inside.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
IMAGE="${GEN_IMAGE:-physai-general:latest}"
GPU="${GPU:-all}"
CACHE_PREFIX="${CACHE_PREFIX:-physai-gen}"

# shellcheck disable=SC1091
[ -f "${REPO_ROOT}/group/config.env" ] && source "${REPO_ROOT}/group/config.env"

build_image() {
    docker build -f "${REPO_ROOT}/group/docker/Dockerfile.gen" \
        --build-arg USER_UID="$(id -u)" --build-arg USER_GID="$(id -g)" \
        -t "${IMAGE}" "${REPO_ROOT}/group/docker"
}
if [ "${1:-}" = "--build" ]; then
    shift; build_image
    [ "$#" -gt 0 ] || exit 0
elif ! docker image inspect "${IMAGE}" >/dev/null 2>&1; then
    build_image
fi

mkdir -p "${REPO_ROOT}/datasets" "${REPO_ROOT}/outputs"

tty_flags=(-i)
[ -t 0 ] && [ -t 1 ] && tty_flags=(-it)

if [ "$#" -gt 0 ]; then inner_cmd="$(printf '%q ' "$@")"; else inner_cmd="/bin/bash"; fi

docker run --rm "${tty_flags[@]}" \
    --gpus "\"device=${GPU}\"" \
    --ipc=host \
    -v "${REPO_ROOT}:/workspace/physicalai" \
    -v "${CACHE_PREFIX}-venv:/opt/venv" \
    -v "${CACHE_PREFIX}-home:/home/dev" \
    -e HF_USER="${HF_USER:-}" \
    ${WANDB_API_KEY:+-e WANDB_API_KEY} \
    "${IMAGE}" \
    bash -lc "
        set -e
        cd /workspace/physicalai
        # Sync only when uv.lock changed: a plain sync would swap torch back to cu126.
        lock_hash=\$(sha256sum uv.lock | cut -d' ' -f1)
        if [ \"\$(cat /opt/venv/.lock-hash 2>/dev/null)\" != \"\$lock_hash\" ]; then
            uv sync --frozen --extra dev
            # uv.lock pins torch 2.7.0+cu126, which has no sm_120 (RTX 50xx / Blackwell)
            # kernels. Same versions built for CUDA 12.8, as in the simulator image.
            uv pip install --python /opt/venv/bin/python --reinstall \
                --index-url https://download.pytorch.org/whl/cu128 torch==2.7.0 torchvision==0.22.0
            echo \"\$lock_hash\" > /opt/venv/.lock-hash
        fi
        export UV_NO_SYNC=1   # keep uv run from re-syncing torch back to cu126
        ${inner_cmd}
    "
