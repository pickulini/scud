import json, sys, collections
d = json.load(open(sys.argv[1]))
for key in ("violations", "unconnected_items", "schematic_parity"):
    items = d.get(key, [])
    c = collections.Counter((i["severity"], i["type"]) for i in items)
    print(key, len(items), dict(c))
    for i in items:
        if i["severity"] == "error" or key == "unconnected_items":
            print("  ", i["type"], "|", i["description"][:60], "|", " ; ".join(x["description"][:70] + "@%.2f,%.2f" % (x["pos"]["x"], x["pos"]["y"]) for x in i["items"]))
