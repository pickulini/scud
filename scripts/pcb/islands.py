# islands.py <board>: островки заливок GND: для каждого фрагмента — bbox, площадь, есть ли внутри переходные/пады
import sys, pcbnew
from pcbnew import ToMM
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
pads = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname() == "GND"]
for z in b.Zones():
    if z.GetNetname() != "GND" or z.GetIsRuleArea(): continue
    for layer in z.GetLayerSet().Seq():
        fp = z.GetFilledPolysList(layer)
        for i in range(fp.OutlineCount()):
            o = fp.Outline(i); bb = o.BBox()
            nv = sum(1 for v in vias if fp.Contains(v.GetPosition()) and o.PointInside(v.GetPosition()))
            npd = sum(1 for p in pads if p.IsOnLayer(layer) and o.PointInside(p.GetPosition()))
            area = abs(o.Area()) / 1e12
            if nv <= 2 or area < 4:
                print("%-6s #%d area %.2f mm2 bbox x %.1f..%.1f y %.1f..%.1f vias %d pads %d" % (b.GetLayerName(layer), i, area,
                      ToMM(bb.GetLeft()) - O, ToMM(bb.GetRight()) - O, ToMM(bb.GetTop()) - O, ToMM(bb.GetBottom()) - O, nv, npd))
