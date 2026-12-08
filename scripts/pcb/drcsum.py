import json,sys,collections
d=json.load(open(sys.argv[1]))
c=collections.Counter(v["type"] for v in d["violations"])
print("violations:",dict(c),"unconnected:",len(d["unconnected_items"]))
for v in d["violations"]:
    if v["type"] in ("courtyards_overlap","copper_edge_clearance","pth_inside_courtyard","npth_inside_courtyard","malformed_courtyard","clearance","hole_clearance","shorting_items","items_not_allowed"):
        print(" ",v["type"],"|"," ; ".join(i["description"][:70] for i in v["items"]))
