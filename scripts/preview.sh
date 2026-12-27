#!/bin/zsh
# preview.sh outdir width samples CAM...   (rebuilds are separate)
B=/Applications/Blender.app/Contents/MacOS/Blender; o=$1; w=$2; s=$3; shift 3
for c in $@; do $B -b Saturn_ISV.blend --python scripts/4_render.py -- $c $o/$c.png $w $s 2>&1 | grep -iE "error|Saved: "; done
