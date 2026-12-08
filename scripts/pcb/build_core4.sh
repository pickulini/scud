#!/bin/sh
# build_core4.sh NAME — core rev3c до DSN: расстановка -> QSPI -> фанаут RP2040 -> фанаут ESP -> заливки -> фанаут GND -> DSN
set -e
cd "$(dirname "$0")"
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
N=${1:-c4a}
q() { "$@" 2>&1 | grep -v "assert\|swig/python\|unassigned" || true; }
q $P gen_core4.py ${N}_place.kicad_pcb
q $P qspi_route.py ${N}_place.kicad_pcb ${N}_q.kicad_pcb
q $P fanout_rp4.py ${N}_q.kicad_pcb ${N}_r.kicad_pcb
q $P fanout_esp4.py ${N}_r.kicad_pcb ${N}_s.kicad_pcb
q $P j1_fanout.py ${N}_s.kicad_pcb ${N}_t.kicad_pcb
sh drcq.sh ${N}_t.kicad_pcb
q $P core_zones4.py ${N}_t.kicad_pcb ${N}.kicad_pcb
cp core3z.kicad_pro ${N}.kicad_pro
q $P ../work2/fanout.py ${N}.kicad_pcb GND "" U7.4,U7.9,U6.19,U1.41,SD1.SH
sh drcq.sh ${N}.kicad_pcb
q $P ../work2/export_dsn.py ${N}
q $P dsn_keepouts.py ${N}.kicad_pcb ${N}.dsn
echo BUILD_OK
