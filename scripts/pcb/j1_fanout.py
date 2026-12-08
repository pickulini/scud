# j1_fanout.py <in> <out>: ручной заблокированный фанаут разъёма экрана J1 (пады 2-6, 8, 9 -> ряд переходных
# 0.56/0.3 на y 31.7; LEDA/LEDK вправо по F) и GND-переходное у U5.4 (TPS61023).
import sys, pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
P = lambda x, y: V(MM(O + x), MM(O + y))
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
pcbnew.SaveBoard(sys.argv[2], b); print("j1 fanout done")
