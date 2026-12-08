# fix_dw.py <in> <out>: R17 (1 кОм VBAT->VDD DW01A) и C12 (VDD-BM) перенесены вправо от U4, вплотную к выводам 5/6;
# местная разводка снята, DW_VDD и BM проложены вручную (заблокированы), остальное доразводит connect_unc2.
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
P = lambda x, y: V(MM(O + x), MM(O + y))
mm = lambda p: (ToMM(p.x) - O, ToMM(p.y) - O)
u4 = b.FindFootprintByReference("U4"); u4.SetOrientationDegrees(0)
r17 = b.FindFootprintByReference("R17"); r17.SetPosition(P(26.9, 56.1)); r17.SetOrientationDegrees(180)
# (BT1 остаётся на месте)
c12 = b.FindFootprintByReference("C12"); c12.SetPosition(P(26.9, 55.0)); c12.SetOrientationDegrees(0)
U = {p.GetNumber(): mm(p.GetPosition()) for p in u4.Pads()}
R = {p.GetNetname(): mm(p.GetPosition()) for p in r17.Pads()}
C = {p.GetNetname(): mm(p.GetPosition()) for p in c12.Pads()}
print("U4", U, "R17", R, "C12", C)
N = {n: b.FindNet(n) for n in ("DW_VDD", "BM", "G_DIS")}
nets = {"BM", "G_DIS", "G_CHG", "DW_VDD", "CHG_CHRG", "CHG_STBY", "VBAT"}
box = (19.0, 50.5, 28.2, 58.4)
rm = 0
for t in list(b.GetTracks()):
    if t.IsLocked(): continue
    pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
    xy = [mm(p) for p in pts]
    inb = any(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in xy)
    u4g = t.GetNetname() == "GND" and any(abs(x - 23.8) < 2.2 and abs(y - 56.0) < 1.8 for x, y in xy)
    if inb and (t.GetNetname() in nets or u4g): b.Remove(t); rm += 1
def path(net, pts, w=0.25):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(N[net]); t.SetLocked(True); b.Add(t)
x5, y5 = U["5"]; x6, y6 = U["6"]
xr, yr = R["DW_VDD"]; xc, yc = C["DW_VDD"]; xb, yb = C["BM"]
path("DW_VDD", [(x5, y5), (xr - 0.4, y5), (xr, yr)])
path("DW_VDD", [(xc, yc), (xr, yr)])
path("BM", [(x6, y6), (x6, 54.3), (xb, 54.3), (xb, yb)])
x1, y1 = U["1"]; path("G_DIS", [(x1, y1), (21.74, y1 - 0.92), (21.74, 53.375)])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("removed", rm)
