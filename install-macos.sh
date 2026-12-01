#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SKIN_SRC="${SCRIPT_DIR}/XDJ_RX3"

SANDBOX_BASE="${HOME}/Library/Containers/org.mixxx.mixxx/Data/Library/Application Support/Mixxx/skins"
CLASSIC_BASE="${HOME}/Library/Application Support/Mixxx/skins"

if [[ -d "$(dirname "${SANDBOX_BASE}")" ]]; then
  TARGET_DIR="${SANDBOX_BASE}/XDJ_RX3"
else
  TARGET_DIR="${CLASSIC_BASE}/XDJ_RX3"
fi

if [[ "${1:-}" == "--target" && -n "${2:-}" ]]; then
  TARGET_DIR="$2"
fi

mkdir -p "$(dirname "${TARGET_DIR}")"
rm -rf "${TARGET_DIR}"
cp -R "${SKIN_SRC}" "${TARGET_DIR}"

echo "Installed XDJ_RX3 skin -> ${TARGET_DIR}"
echo "Launch Mixxx and select 'XDJ_RX3' in Preferences -> Interface -> Skin."
