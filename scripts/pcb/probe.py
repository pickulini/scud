# probe.py <board> x y r [x y r ...]: что лежит рядом с точкой (пады, дорожки, переходные), мм от начала платы
import sys, math, pcbnew
from pcbnew import ToMM
b = pcbnew.LoadBoard(sys.argv[1]); a = list(map(float, sys.argv[2:]))
O = 100.0
def d_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)
for i in range(0, len(a), 3):
    x, y, r = a[i:i + 3]; print("=== near (%.2f, %.2f) r=%.1f" % (x, y, r))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            px, py = ToMM(p.GetPosition().x) - O, ToMM(p.GetPosition().y) - O
            if math.hypot(px - x, py - y) < r:
                s = p.GetBoundingBox()
                print("  PAD %s.%s %-10s %s (%.2f,%.2f) bb %.2f..%.2f x %.2f..%.2f %s" % (fp.GetReference(), p.GetNumber(), p.GetNetname(),
                      "B" if p.IsOnLayer(pcbnew.B_Cu) and not p.IsOnLayer(pcbnew.F_Cu) else ("TH" if p.HasHole() else "F"), px, py,
                      ToMM(s.GetLeft()) - O, ToMM(s.GetRight()) - O, ToMM(s.GetTop()) - O, ToMM(s.GetBottom()) - O, "L" if fp.IsLocked() else ""))
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            px, py = ToMM(t.GetPosition().x) - O, ToMM(t.GetPosition().y) - O
            if math.hypot(px - x, py - y) < r: print("  VIA %-10s (%.2f,%.2f) d%.2f %s" % (t.GetNetname(), px, py, ToMM(t.GetWidth()), "L" if t.IsLocked() else ""))
        else:
            x1, y1, x2, y2 = ToMM(t.GetStart().x) - O, ToMM(t.GetStart().y) - O, ToMM(t.GetEnd().x) - O, ToMM(t.GetEnd().y) - O
            if d_seg(x, y, x1, y1, x2, y2) < r:
                print("  TRK %-10s %-5s w%.2f (%.2f,%.2f)-(%.2f,%.2f) %s" % (t.GetNetname(), t.GetLayerName(), ToMM(t.GetWidth()), x1, y1, x2, y2, "L" if t.IsLocked() else ""))
