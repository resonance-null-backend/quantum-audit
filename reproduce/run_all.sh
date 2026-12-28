#!/usr/bin/env bash
# Rebuild five probes from one committed Aer tree, ignoring local edits.
set -euo pipefail
if [[ $# != 1 ]]; then
    echo "Usage: bash reproduce/run_all.sh PATH_TO_AER_REPOSITORY" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")" && pwd)
python=${PYTHON:-python3}
rev=$("$python" -c '
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    print(json.load(f)["source_revisions"]["Qiskit/qiskit-aer"])
' "$root/../evidence/github.json")
[[ $rev =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid Aer revision" >&2; exit 1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
echo "Qiskit Aer $rev" >&2
if ! git --no-replace-objects -C "$1" cat-file -e "$rev^{commit}"; then
    echo "Fetch the pinned Aer commit first. See reproduce/README.md." >&2
    exit 1
fi
git --no-replace-objects -C "$1" archive --format=tar "$rev" src > "$tmp/aer.tar"

run() {
    local build=$1 patch
    shift
    echo "Building $build" >&2
    # Keep git apply rooted here even when TMPDIR is inside another repository.
    git init --quiet --template= "$tmp/$build"
    tar -xf "$tmp/aer.tar" -C "$tmp/$build"
    for patch in "$@"; do
        git -C "$tmp/$build" apply --whitespace=error "$root/patches/$patch.patch"
    done
    bash "$root/run_grid.sh" "$tmp/$build" > "$tmp/$build.txt"
}

run base
run weights weights
run spectator spectator
run whole whole
run joint weights spectator whole
"$python" "$root/check.py" "$tmp"
