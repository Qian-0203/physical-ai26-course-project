# Shared helpers for group/pipeline/*.sh. Sourced, not executed.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${REPO_ROOT}"

if [ ! -f group/config.env ]; then
    echo "group/config.env is missing: cp group/config.env.example group/config.env" >&2
    exit 1
fi
# shellcheck disable=SC1091
source group/config.env

for var in HF_USER TASK DATASET_NAME; do
    if [ "${!var:-TODO}" = "TODO" ]; then
        echo "Set ${var} in group/config.env first." >&2
        exit 1
    fi
done

case "${TASK}" in
    cup_stacking)          TASK_ID=HCIS-CupStacking-SingleArm-v0 ;;
    cutlery_arrangement)   TASK_ID=HCIS-CutleryArrangement-SingleArm-v0 ;;
    toy_blocks_collection) TASK_ID=HCIS-ToyBlocksCollection-SingleArm-v0 ;;
    *) echo "Unknown TASK=${TASK}" >&2; exit 1 ;;
esac
EVAL_FILE="eval/${TASK}_eval.py"
DATASET_REPO="${HF_USER}/${DATASET_NAME}"
DATASET_DIR="datasets/${DATASET_REPO}"
STORE_DIR="stores/${DATASET_NAME}"
CMD_LOG="group/experiments/commands.log"

# Append the command, time, and git commit to the command log (for reproducibility).
log_cmd() {
    local rev
    rev="$(git -c safe.directory='*' rev-parse --short HEAD 2>/dev/null || echo unknown)"
    git -c safe.directory='*' diff --quiet 2>/dev/null || rev="${rev}+dirty"
    printf '%s\t%s\t%s\n' "$(date -Iseconds)" "${rev}" "$*" >> "${CMD_LOG}"
}

# Run a command in the simulator environment: directly if we are already in the
# container or in a .venv-sim shell, otherwise through the container launcher.
in_sim() {
    log_cmd "[sim] $*"
    if [ -d /workspace/physicalai ] || [[ "${VIRTUAL_ENV:-}" == *.venv-sim ]]; then
        "$@"
    else
        group/docker/run_sim.sh "$@"
    fi
}

# Run a command in the general environment: the host .venv if it exists
# (make install-gen), otherwise the general container (group/docker/run_gen.sh).
# Force one with GEN_MODE=host|docker.
in_gen() {
    log_cmd "[gen] $*"
    local mode="${GEN_MODE:-auto}"
    if [ "${mode}" = auto ]; then
        if [ "${UV_PROJECT_ENVIRONMENT:-}" = /opt/venv ] || [ -x .venv/bin/python ]; then
            mode=host
        else
            mode=docker
        fi
    fi
    if [ "${mode}" = host ]; then
        uv run "$@"
    else
        group/docker/run_gen.sh uv run "$@"
    fi
}

# Specs that are filled in (no "TODO" left). Verify/compare use all of them.
filled_specs() {
    local f
    for f in my_specs/*.ttl; do
        [ -e "$f" ] || continue
        # Only code counts: the shipped comments themselves say "TODO".
        if sed 's/#.*//' "$f" | grep -q '"TODO"'; then
            echo "skip (still has TODO): $f" >&2
        else
            echo "$f"
        fi
    done
}
