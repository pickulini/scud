# addtrk.py <in> <out> NET layer w x1 y1 x2 y2 [x3 y3 ...] [--via x y]: добавить заблокированную дорожку (координаты платы, мм)
import sys, pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V
a = sys.argv; b = pcbnew.LoadBoard(a[1]); out = a[2]; net = b.FindNet(a[3]); L = b.GetLayerID(a[4]); w = float(a[5])
rest = a[6:]; vias = []
if "--via" in rest:
    k = rest.index("--via"); vv = list(map(float, rest[k + 1:])); rest = rest[:k]
    vias = list(zip(vv[0::2], vv[1::2]))
xs = list(map(float, rest)); pts = list(zip(xs[0::2], xs[1::2]))
P = lambda x, y: V(MM(100 + x), MM(100 + y))
for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
    t = pcbnew.PCB_TRACK(b); t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2)); t.SetWidth(MM(w)); t.SetLayer(L); t.SetNet(net); t.SetLocked(True); b.Add(t)
for x, y in vias:
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(net); v.SetLocked(True); b.Add(v)
pcbnew.SaveBoard(out, b); print("added", len(pts) - 1, "segs", len(vias), "vias")
