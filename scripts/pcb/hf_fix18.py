# hf_fix18.py <in> <out>: подключить DGUARD (U2.18) к P3V3 переходным над выводом; R171 сдвинут вправо,
# RBIAS проложен заново; мешающие незаблокированные дорожки в окне снимаются (их потом доразводит connect_unc).
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1])
P = lambda x, y: V(MM(100 + x), MM(100 + y))
def inb(p, x0, y0, x1, y1): return x0 <= ToMM(p.x) - 100 <= x1 and y0 <= ToMM(p.y) - 100 <= y1
rm = []
for t in list(b.GetTracks()):
    if t.IsLocked(): continue
    s, e = t.GetStart(), t.GetEnd()
    if inb(s, 8.6, 51.8, 11.6, 54.2) or inb(e, 8.6, 51.8, 11.6, 54.2): rm.append(t)
for t in rm: b.Remove(t)
r = b.FindFootprintByReference("R171"); r.SetPosition(P(10.9, 52.6))
def path(net, pts, w):
    n = b.FindNet(net)
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(n); t.SetLocked(True); b.Add(t)
def via(net, x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
path("P3V3", [(10.0, 54.4), (10.0, 53.75)], 0.25); via("P3V3", 10.0, 53.75)
path("CC_RBIAS", [(10.5, 54.4), (10.5, 54.0), (10.9, 53.6), (10.9, 53.11)], 0.2)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("fix18: removed", len(rm))
