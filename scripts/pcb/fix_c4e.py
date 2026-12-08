# fix_c4e.py <in> <out>: подготовка к повторному проходу Freerouting:
# 1) снимает незаблокированные дорожки/переходные, задевающие окна у J1 (шлейф экрана) и U5 (5 В);
# 2) ручной заблокированный фанаут J1: пады 2-6, 8, 9 -> ряд переходных 0.56/0.3 (y 31.7), LEDA/LEDK вправо;
# 3) GND U5.4 -> переходное.
import sys, math, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
P = lambda x, y: V(MM(O + x), MM(O + y))
WIN = [(12.8, 27.3, 20.2, 33.7), (29.0, 52.0, 33.0, 56.2)]
def seg_hits_box(x1, y1, x2, y2, bx):
    X0, Y0, X1, Y1 = bx
    for i in range(41):
        t = i / 40; x = x1 + (x2 - x1) * t; y = y1 + (y2 - y1) * t
        if X0 <= x <= X1 and Y0 <= y <= Y1: return True
    return False
rm = 0
for t in list(b.GetTracks()):
    if t.IsLocked(): continue
    if t.GetClass() == "PCB_VIA":
        x, y = ToMM(t.GetPosition().x) - O, ToMM(t.GetPosition().y) - O
        hit = any(bx[0] - 0.3 <= x <= bx[2] + 0.3 and bx[1] - 0.3 <= y <= bx[3] + 0.3 for bx in WIN)
    else:
        x1, y1, x2, y2 = ToMM(t.GetStart().x) - O, ToMM(t.GetStart().y) - O, ToMM(t.GetEnd().x) - O, ToMM(t.GetEnd().y) - O
        hit = any(seg_hits_box(x1, y1, x2, y2, bx) for bx in WIN)
    if hit: b.Remove(t); rm += 1
def path(net, pts, w=0.2, layer=pcbnew.F_Cu):
    n = b.FindNet(net); assert n, net
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(n); t.SetLocked(True); b.Add(t)
def via(net, x, y, d=0.56):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(0.3)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
PB, VY = 29.8, 31.7
for pad, net, vx in ((2, "LCD_RST", 13.25), (3, "SD_MOSI", 14.0), (4, "SD_SCK", 14.75), (5, "LCD_CS", 15.5),
                     (6, "LCD_DC", 16.25), (8, "GND", 17.0), (9, "P3V3", 17.75)):
    px = 13.75 + 0.5 * (pad - 1); s = vx - px
    pts = [(px, 29.15), (px, PB + 0.2)]
    if abs(s) > 1e-6: pts.append((vx, PB + 0.2 + abs(s)))
    pts.append((vx, VY)); path(net, pts); via(net, vx, VY)
path("LCD_LEDA", [(18.25, 29.15), (18.25, 30.15), (18.8, 30.7), (20.0, 30.7)])
path("LCD_LEDK", [(18.75, 29.15), (18.75, 30.0), (19.0, 30.25), (20.0, 30.25)])
# U5.4 GND -> переходное под корпусом
path("GND", [(30.91, 54.10), (30.9, 54.75)], 0.3); via("GND", 30.9, 54.75, 0.6)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("removed", rm)
