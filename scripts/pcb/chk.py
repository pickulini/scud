import json,collections,sys
d=json.load(open(sys.argv[1]))
print(dict(collections.Counter(v['type'] for v in d['violations'])),"unconnected",len(d['unconnected_items']))
for v in d['violations']:
    if v['type'] not in ('silk_over_copper','silk_overlap','silk_edge_clearance','lib_footprint_issues','lib_footprint_mismatch','text_height','text_thickness'):
        print(' ',v['type'],'|',' ; '.join(i['description'][:60] for i in v['items']))
for u in d['unconnected_items']: print('  UNC',' ; '.join(i['description'][:60] for i in u['items']))
