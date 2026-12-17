#!/bin/bash
cd "$(dirname "$0")"
exec /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup -t 4 --python-exit-code 1 --python atelier.py
