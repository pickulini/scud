#!/bin/sh
# build_core.sh NAME — генерация core rev3 до DSN для Freerouting:
# расстановка -> QSPI вручную -> фанаут RP2040 -> фанаут ESP -> заливки -> фанаут GND -> DSN
set -e
cd "$(dirname "$0")"
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
N=${1:-core3v}
q() { "$@" 2>&1 | grep -v "assert\|swig/python" || true; }
q $P gen_core3.py ${N}_place.kicad_pcb
q $P qspi_route.py ${N}_place.kicad_pcb ${N}_q.kicad_pcb
q $P fanout_rp.py ${N}_q.kicad_pcb ${N}_r.kicad_pcb
q $P fanout_esp.py ${N}_r.kicad_pcb ${N}_t.kicad_pcb
cp core3z.kicad_pro ${N}_t.kicad_pro
$K pcb drc --format json -o ${N}_t.json ${N}_t.kicad_pcb >/dev/null
$P -c "
import json
d=json.load(open('${N}_t.json'))
v=[x for x in d['violations'] if 'silk' not in x['type'] and 'dangling' not in x['type'] and 'H1' not in str(x) and 'H2' not in str(x)]
print('pre-route violations:', len(v))
for x in v: print(' ', x['type'], ' || '.join(i['description'][:40]+' @%.2f,%.2f'%(i['pos']['x']-100,i['pos']['y']-100) for i in x['items']))"
q $P core_zones.py ${N}_t.kicad_pcb ${N}.kicad_pcb
cp core3z.kicad_pro ${N}.kicad_pro
q $P ../work2/fanout.py ${N}.kicad_pcb GND "" U7.4,U7.9,U6.19
q $P ../work2/export_dsn.py ${N}
echo BUILD_OK
