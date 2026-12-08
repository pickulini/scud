#!/bin/sh
# hf3d_step.sh IN OUT — refill + DRC-сводка
cd "$(dirname "$0")"
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$P refill.py $1 $2 2>&1 | tail -1
B=${2%.kicad_pcb}; cp hf3d.kicad_pro $B.kicad_pro 2>/dev/null
$K pcb drc --format json -o ${B}_drc.json $2 >/dev/null
python3 -c "
import json,collections
d=json.load(open('${B}_drc.json'))
v=[x for x in d['violations'] if 'silk' not in x['type'] and 'dangling' not in x['type']]
print('viol',len(v),dict(collections.Counter(x['type'] for x in v)),'unc',len(d['unconnected_items']))
for x in v[:40]: print(' ', x['type'], ' || '.join(i['description'][:45]+' @%.2f,%.2f'%(i['pos']['x']-100,i['pos']['y']-100) for i in x['items']))
"
