#!/bin/sh
mkdir -p ~/scud_pcb/case3/boards ~/scud_pcb/case3/out
cd ~/scud_pcb/rev3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$K pcb export step --subst-models --force -o ~/scud_pcb/case3/boards/core.step core3c_final.kicad_pcb 2>&1 | tail -2
$K pcb export step --subst-models --force -o ~/scud_pcb/case3/boards/hf.step hf3c_final.kicad_pcb 2>&1 | tail -2
$K pcb export step --subst-models --force -o ~/scud_pcb/case3/boards/lf.step lf3_final.kicad_pcb 2>&1 | tail -2
ls -la ~/scud_pcb/case3/boards
