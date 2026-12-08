# island_vias.py <in> <out>: GND-переходные в островки заливки GND, где есть пады, но нет переходных
import sys, math, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
gnd = b.FindNet("GND")
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
pads = [p for fp in b.GetFootprints() for p in fp.Pads()]
trks = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
allv = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
keep = [z for z in b.Zones() if z.GetIsRuleArea()] + [z for fp in b.GetFootprints() for z in fp.Zones() if z.GetIsRuleArea()]
R = MM(0.3); CL = MM(0.17)
def dseg(p, a, c):
    dx, dy = c.x - a.x, c.y - a.y; L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L))
    return math.hypot(p.x - a.x - u * dx, p.y - a.y - u * dy)
def ok(p):
    for z in keep:
        if z.GetDoNotAllowVias() and z.Outline().Contains(p): return False
    for t in trks:
        if t.GetNetname() == "GND": continue
        if dseg(p, t.GetStart(), t.GetEnd()) < R + CL + t.GetWidth() / 2: return False
    for v in allv:
        if math.hypot(p.x - v.GetPosition().x, p.y - v.GetPosition().y) < R + v.GetWidth() / 2 + MM(0.2): return False
    for pd in pads:
        if pd.GetNetname() == "GND" and not pd.HasHole(): continue
        bb = pd.GetBoundingBox(); m = R + CL
        if bb.GetLeft() - m < p.x < bb.GetRight() + m and bb.GetTop() - m < p.y < bb.GetBottom() + m: return False
    return True
added = []
for z in list(b.Zones()):
    if z.GetNetname() != "GND" or z.GetIsRuleArea(): continue
    for layer in z.GetLayerSet().Seq():
        if layer not in (pcbnew.F_Cu, pcbnew.B_Cu): continue
        fp = z.GetFilledPolysList(layer)
        for i in range(fp.OutlineCount()):
            o = fp.Outline(i)
            if any(o.PointInside(v.GetPosition()) for v in vias + added): continue
            if not any(p.GetNetname() == "GND" and p.IsOnLayer(layer) and o.PointInside(p.GetPosition()) for p in pads): continue
            bb = o.BBox(); best = None
            for gx in range(int(bb.GetLeft()), int(bb.GetRight()), MM(0.1)):
                for gy in range(int(bb.GetTop()), int(bb.GetBottom()), MM(0.1)):
                    p = V(gx, gy)
                    if not o.PointInside(p): continue
                    # via must lie fully inside the island
                    if ok(p): best = p; break
                if best: break
            if best:
                v = pcbnew.PCB_VIA(b); v.SetPosition(best); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd); b.Add(v); added.append(v)
                print("via %s (%.2f, %.2f)" % (b.GetLayerName(layer), ToMM(best.x) - O, ToMM(best.y) - O))
            else:
                print("no spot %s island bbox x %.1f..%.1f y %.1f..%.1f" % (b.GetLayerName(layer), ToMM(bb.GetLeft()) - O, ToMM(bb.GetRight()) - O, ToMM(bb.GetTop()) - O, ToMM(bb.GetBottom()) - O))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b)
