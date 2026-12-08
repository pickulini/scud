#!/bin/sh
# render.sh FILE.kicad_pcb — SVG верх/низ для просмотра
cd "$(dirname "$0")"
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
F=$1; B=${F%.kicad_pcb}
$K pcb export svg --mode-single -l F.Cu,F.Silkscreen,F.Fab,Cmts.User,Edge.Cuts --exclude-drawing-sheet --fit-page-to-board -o ${B}_top.svg $F >/dev/null 2>&1
$K pcb export svg --mode-single -l B.Cu,B.Silkscreen,B.Fab,Edge.Cuts --mirror --exclude-drawing-sheet --fit-page-to-board -o ${B}_bot.svg $F >/dev/null 2>&1
ls -la ${B}_top.svg ${B}_bot.svg
