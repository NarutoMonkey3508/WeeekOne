#!/bin/bash
# still.sh OUT.jpg shot:frame ...   contact sheet of single frames (SC sets the resolution)
cd "$(dirname "$0")"; o=$1; shift; SC=${SC:-.5} python3 render.py still "$o" "$@"
