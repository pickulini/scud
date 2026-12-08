#!/bin/sh
cd ~/scud_pcb/rev3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
for B in core3c_final hf3c_final lf3_final; do
  $K pcb export glb --subst-models --include-tracks --include-pads --include-zones -o $B.glb $B.kicad_pcb >/dev/null 2>&1 || $K pcb export glb -o $B.glb $B.kicad_pcb
done
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 ~/scud_pcb/case3/dump_mech3.py 2>&1 | grep -v "Debug\|assert\|swig"
ls -la *.glb mech3.json
