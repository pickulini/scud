import sys, json, pcbnew
from pcbnew import FromMM as MM
b = pcbnew.LoadBoard(sys.argv[1]); d = json.load(open(sys.argv[3])); n = 0
pos = [(MM(i["pos"]["x"]), MM(i["pos"]["y"])) for v in d["violations"] if v["type"] in ("via_dangling", "track_dangling") for i in v["items"]]
items = list(b.GetTracks())
def near(p): return any(abs(p.x - x) < MM(0.05) and abs(p.y - y) < MM(0.05) for x, y in pos)
for v in items:
    if v.Type() == pcbnew.PCB_VIA_T: hit = near(v.GetPosition())
    else:
        s_, e_ = v.GetStart(), v.GetEnd(); m_ = pcbnew.VECTOR2I((s_.x + e_.x) // 2, (s_.y + e_.y) // 2)
        hit = near(s_) or near(e_) or near(m_)
    if hit: b.Remove(v); n += 1
pcbnew.SaveBoard(sys.argv[2], b); print("removed", n)
