#!/bin/sh
# post_core4.sh NAME (rev3c) — после Freerouting: импорт SES -> DRC -> дотрассировка (2 прохода) -> GND-сшивка -> DRC
cd "$(dirname "$0")"
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
N=$1
q() { "$@" 2>&1 | grep -v "assert\|swig/python" || true; }
[ -n "$NOIMPORT" ] || q $P import_ses4.py $N
q $P p3v3_zone4.py ${N}_routed.kicad_pcb ${N}_z.kicad_pcb
cp core3z.kicad_pro ${N}_z.kicad_pro
$K pcb drc --format json -o ${N}_r.json ${N}_z.kicad_pcb >/dev/null
q $P connect_unc.py ${N}_z.kicad_pcb ${N}_c1.kicad_pcb ${N}_r.json | grep -c connected
cp core3z.kicad_pro ${N}_c1.kicad_pro
$K pcb drc --format json -o ${N}_c1.json ${N}_c1.kicad_pcb >/dev/null
q env WIN=8 LIMIT=2500000 $P connect_unc2.py ${N}_c1.kicad_pcb ${N}_c2.kicad_pcb ${N}_c1.json | grep -c connected
q $P stitch.py ${N}_c2.kicad_pcb ${N}_cs.kicad_pcb
cp core3z.kicad_pro ${N}_cs.kicad_pro
$K pcb drc --format json -o ${N}_cs.json ${N}_cs.kicad_pcb >/dev/null
$P -c "
import json,collections
d=json.load(open('${N}_cs.json'))
v=[x for x in d['violations'] if 'silk' not in x['type'] and 'H1' not in str(x) and 'H2' not in str(x)]
print('viol',len(v),dict(collections.Counter(x['type'] for x in v)))
for x in v:
  if 'dangling' not in x['type']: print(' ',x['type'],' || '.join(i['description'][:45]+' @%.1f,%.1f'%(i['pos']['x']-100,i['pos']['y']-100) for i in x['items']))
u=d['unconnected_items'];print('unc',len(u))
for x in u:
  a,b=x['items'][0],x['items'][-1]
  print('  %-50s (%.1f,%.1f) -> %-45s (%.1f,%.1f)'%(a['description'][:50],a['pos']['x']-100,a['pos']['y']-100,b['description'][:45],b['pos']['x']-100,b['pos']['y']-100))
" > ${N}_summary.txt
echo POST_DONE >> ${N}_summary.txt
