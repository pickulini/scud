#!/bin/sh
# drcq.sh FILE.kicad_pcb — DRC и краткая сводка (без silk/dangling)
cd "$(dirname "$0")"
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
F=$1; B=${F%.kicad_pcb}
cp core3z.kicad_pro $B.kicad_pro
$K pcb drc --format json -o $B.json $F >/dev/null
$P -c "
import json,collections
d=json.load(open('$B.json'))
v=[x for x in d['violations'] if 'silk' not in x['type'] and 'dangling' not in x['type']]
print('viol',len(v),dict(collections.Counter(x['type'] for x in v)),'unc',len(d['unconnected_items']))
for x in v[:60]: print(' ', x['type'], ' || '.join(i['description'][:40]+' @%.2f,%.2f'%(i['pos']['x']-100,i['pos']['y']-100) for i in x['items']))
"
