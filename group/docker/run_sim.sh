#!/usr/bin/env bash
# Isaac Lab container launcher for a local desktop machine.
#
# Same container as `make launch-isaaclab` (same image, mounts, and env), plus:
#   * named volumes for the Isaac Sim shader/kit caches, so only the very first
#     start compiles shaders (upstream uses --rm with no cache volumes, so every
#     start recompiles for several minutes);
#   * the host Hugging Face token mounted read-only, and HF_USER passed in;
#   * an optional command, so the pipeline scripts can run non-interactively.
#
# Usage (from anywhere):
#   group/docker/run_sim.sh                 # interactive shell in the container
#   group/docker/run_sim.sh python scripts/rollout.py ...   # run one command
#   group/docker/run_sim.sh --build         # (re)build the image first
#
# The image is built from the upstream Dockerfile with `make build-isaaclab`.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
IMAGE="${IMAGE:-leisaac-isaaclab:latest}"
GPU="${GPU:-all}"
CONTAINER_NAME="${CONTAINER_NAME:-isaaclab}"
CACHE_PREFIX="${CACHE_PREFIX:-physai-isaac}"

# shellcheck disable=SC1091
[ -f "${REPO_ROOT}/group/config.env" ] && source "${REPO_ROOT}/group/config.env"

# Same as `make build-isaaclab`, without needing make on the machine.
build_image() {
    git -C "${REPO_ROOT}" submodule update --init --recursive
    docker build -f "${REPO_ROOT}/Dockerfile" -t "${IMAGE}" "${REPO_ROOT}"
}

if [ "${1:-}" = "--build" ]; then
    shift
    build_image
    [ "$#" -gt 0 ] || exit 0
elif ! docker image inspect "${IMAGE}" >/dev/null 2>&1; then
    echo "Image ${IMAGE} not found; building it (first build takes a while, ~57 GB of disk)." >&2
    build_image
fi

mkdir -p "${REPO_ROOT}/datasets" "${REPO_ROOT}/outputs"

tty_flags=(-i)
[ -t 0 ] && [ -t 1 ] && tty_flags=(-it)

hf_token_mount=()
if [ -f "${HOME}/.cache/huggingface/token" ]; then
    hf_token_mount=(-v "${HOME}/.cache/huggingface/token:/root/.cache/huggingface/token:ro")
fi

# Command to run inside the container: the given one, or an interactive shell.
if [ "$#" -gt 0 ]; then
    inner_cmd="$(printf '%q ' "$@")"
else
    inner_cmd="/bin/bash"
fi

if [ -n "${DISPLAY:-}" ] && command -v xhost >/dev/null; then
    xhost +local:root >/dev/null || true
    trap 'xhost -local:root >/dev/null || true' EXIT
fi

docker run --rm "${tty_flags[@]}" \
    --name "${CONTAINER_NAME}" \
    --gpus "\"device=${GPU}\"" \
    --net=host \
    --ipc=host \
    --ulimit memlock=-1 \
    --ulimit stack=67108864 \
    -v "${REPO_ROOT}:/workspace/physicalai" \
    -v /workspace/physicalai/.venv \
    -v /workspace/physicalai/.venv-sim \
    -v "${REPO_ROOT}/datasets:/root/.cache/huggingface/lerobot" \
    -v "${CACHE_PREFIX}-ov:/root/.cache/ov" \
    -v "${CACHE_PREFIX}-gl:/root/.cache/nvidia/GLCache" \
    -v "${CACHE_PREFIX}-compute:/root/.nv/ComputeCache" \
    -v "${CACHE_PREFIX}-ovdata:/root/.local/share/ov/data" \
    -v "${CACHE_PREFIX}-warp:/root/.cache/warp" \
    "${hf_token_mount[@]}" \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    -v /usr/share/vulkan/icd.d:/usr/share/vulkan/icd.d:ro \
    -v /etc/vulkan/icd.d:/etc/vulkan/icd.d:ro \
    -e DISPLAY="${DISPLAY:-}" \
    -e HF_USER="${HF_USER:-}" \
    -e COLLECT_RANGE="${COLLECT_RANGE:-eval}" \
    -e OMNI_KIT_ACCEPT_EULA=Y \
    -e PRIVACY_CONSENT=Y \
    -e QT_X11_NO_MITSHM=1 \
    -e NVIDIA_VISIBLE_DEVICES="${GPU}" \
    -e NVIDIA_DRIVER_CAPABILITIES=graphics,display,utility,compute \
    "${IMAGE}" \
    bash -lc "
        for icd in /usr/share/vulkan/icd.d/nvidia_icd.json /etc/vulkan/icd.d/nvidia_icd.json; do
            [ -f \"\$icd\" ] && export VK_ICD_FILENAMES=\"\$icd\" && break
        done
        [ -n \"\${VK_ICD_FILENAMES:-}\" ] || echo 'WARNING: no NVIDIA Vulkan ICD found' >&2
        cd /workspace/physicalai
        status=0
        ${inner_cmd} || status=\$?
        chown -R $(id -u):$(id -g) /workspace/physicalai/datasets /workspace/physicalai/outputs 2>/dev/null || true
        exit \$status
    "
