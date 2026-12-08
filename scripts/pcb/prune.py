# prune.py <in> <out>: итеративное удаление висящих отрезков дорожек (концы ни к чему не подключены)
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
pads = [p for fp in b.GetFootprints() for p in fp.Pads()]
zones = [z for z in b.Zones() if not z.GetIsRuleArea()]
def pad_hit(pt, layer, net):
    for p in pads:
        if p.GetNetCode() == net and p.IsOnLayer(layer) and p.HitTest(pt, 0): return True
    return False
def zone_hit(pt, layer, net):
    for z in zones:
        if z.GetNetCode() == net and z.IsOnLayer(layer) and z.HitTestFilledArea(layer, pt, 0): return True
    return False
removed = 0
for _ in range(1):
    tr = [t for t in b.GetTracks()]
    ends = {}
    for t in tr:
        if t.GetClass() == "PCB_VIA": continue
        for p in (t.GetStart(), t.GetEnd()):
            ends.setdefault((p.x, p.y, t.GetLayer(), t.GetNetCode()), []).append(t)
    vias = [t for t in tr if t.GetClass() == "PCB_VIA"]
    def connected(t, p):
        L, n = t.GetLayer(), t.GetNetCode()
        if len(ends.get((p.x, p.y, L, n), [])) > 1: return True
        for o in tr:
            if o is t or o.GetNetCode() != n: continue
            if o.GetClass() == "PCB_VIA":
                if (o.GetPosition() - p).EuclideanNorm() <= o.GetWidth() // 2: return True
            elif o.GetLayer() == L and o.HitTest(p, 0): return True
        return pad_hit(p, L, n) or zone_hit(p, L, n)
    dead = [t for t in tr if t.GetClass() != "PCB_VIA" and not (connected(t, t.GetStart()) and connected(t, t.GetEnd()))]
    for t in dead: b.Remove(t)
    removed += len(dead)
pcbnew.SaveBoard(sys.argv[2], b); print("pruned", removed)
