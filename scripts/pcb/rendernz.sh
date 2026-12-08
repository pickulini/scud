#!/bin/sh
# rendernz.sh BOARD PREFIX — SVG слоёв F/In2/B без заливок (для разбора тесных мест)
cd "$(dirname "$0")"
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$P -c "
import pcbnew,sys
b=pcbnew.LoadBoard('$1')
for z in list(b.Zones()):
  if not z.GetIsRuleArea(): b.Remove(z)
pcbnew.SaveBoard('/tmp/nz.kicad_pcb',b)" >/dev/null 2>&1
for L in F.Cu In2.Cu B.Cu; do $K pcb export svg --mode-single -l $L,Edge.Cuts --exclude-drawing-sheet --fit-page-to-board -o $2_$L.svg /tmp/nz.kicad_pcb >/dev/null 2>&1; done
ls $2_*.svg
