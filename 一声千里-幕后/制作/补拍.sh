#!/bin/bash
set -eu
cd "$(dirname "$0")"
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" --background --factory-startup -t "${THREADS:-5}" --python-exit-code 1 --python "眨眼.py" -- "$@"
