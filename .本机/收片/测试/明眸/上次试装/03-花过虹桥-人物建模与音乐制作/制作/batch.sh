#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
exec /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup -t "${THREADS:-5}" --python-exit-code 1 --python "$1" -- "${@:2}"
