#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SKIN_SRC="${SCRIPT_DIR}/XDJ_RX3"
TARGET_DIR="${HOME}/.mixxx/skins/XDJ_RX3"
MODE="copy"

usage() {
  cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Install the XDJ_RX3 skin for Mixxx 2.7+ (including gabba43/mixxx bpm-improvements_v1.2).

Options:
  --symlink               Symlink into the target directory instead of copying
  --target <dir>          Install directly to <dir> (default: ~/.mixxx/skins/XDJ_RX3)
  --mixxx-src <repo_dir>  Install into <repo_dir>/res/skins/XDJ_RX3
  -h, --help              Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --symlink)
      MODE="symlink"
      shift
      ;;
    --target)
      TARGET_DIR="$2"
      shift 2
      ;;
    --mixxx-src)
      TARGET_DIR="$2/res/skins/XDJ_RX3"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ ! -f "${SKIN_SRC}/skin.xml" ]]; then
  echo "Error: ${SKIN_SRC}/skin.xml not found." >&2
  exit 1
fi

mkdir -p "$(dirname "${TARGET_DIR}")"
rm -rf "${TARGET_DIR}"

if [[ "${MODE}" == "symlink" ]]; then
  ln -s "${SKIN_SRC}" "${TARGET_DIR}"
  echo "Symlinked XDJ_RX3 skin -> ${TARGET_DIR}"
else
  cp -R "${SKIN_SRC}" "${TARGET_DIR}"
  echo "Installed XDJ_RX3 skin -> ${TARGET_DIR}"
fi

echo "Launch Mixxx and select 'XDJ_RX3' in Preferences -> Interface -> Skin."
