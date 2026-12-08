import sys, pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); out = sys.argv[2]
u = b.FindFootprintByReference("U1")
p = {x.GetNumber(): x for x in u.Pads()}
p7, p5 = p["7"].GetPosition(), p["5"].GetPosition()
print("p7", pcbnew.ToMM(p7.x), pcbnew.ToMM(p7.y), "p5", pcbnew.ToMM(p5.x), pcbnew.ToMM(p5.y))
X = max(p7.x, p5.x) + MM(1.3)
net = p["7"].GetNet()
pts = [p7, V(X, p7.y), V(X, p5.y), p5]
for a, c in zip(pts, pts[1:]):
    t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(MM(0.4)); t.SetLayer(pcbnew.F_Cu); t.SetNet(net); b.Add(t)
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(out, b); print("ok")
