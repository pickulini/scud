#!/bin/sh
# render_all.sh — 3D-рендеры всех плат rev3c (верх, низ, изометрия) в папку renders/
cd "$(dirname "$0")"
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
mkdir -p renders
for B in core3c_final hf3c_final lf3_final; do
  $K pcb render --quality high --side top    -w 1600 -h 2000 --zoom 0.95 -o renders/${B}_top.png $B.kicad_pcb
  $K pcb render --quality high --side bottom -w 1600 -h 2000 --zoom 0.95 -o renders/${B}_bottom.png $B.kicad_pcb
  $K pcb render --quality high --perspective --rotate '-45,0,30' --floor -w 1800 -h 1500 -o renders/${B}_iso.png $B.kicad_pcb
done
ls -la renders
