# clean_drc.py <in> <out> <drc.json> [types]: удалить элементы из отчёта DRC по UUID (по умолчанию: висящие дорожки и переходные)
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); d = json.load(open(sys.argv[3]))
types = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else {"track_dangling", "via_dangling"}
ids = []
for v in d["violations"]:
    if v["type"] in types:
        for i in v["items"]: ids.append(i["uuid"])
byid = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
rm = 0
for u in ids:
    t = byid.pop(u, None)
    if t is not None: b.Remove(t); rm += 1
# заливки перезаполняются отдельно (refill.py)
pcbnew.SaveBoard(sys.argv[2], b); print("removed", rm, "of", len(ids))
