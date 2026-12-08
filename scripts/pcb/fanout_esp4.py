# fanout_esp4.py <in> <out>: «собачьи кости» для сигнальных площадок ESP32-S3-WROOM-1 (U1):
# короткий отвод наружу и переходное (шахматный порядок), всё заблокировано.
# Левый столбец (1-14) -> влево, нижний ряд (15-26) -> вниз, правый столбец (27-39) -> вправо.
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); OX = OY = 100.0
SKIP = {"", "GND"}
u = b.FindFootprintByReference("U1")
def pt(x, y): return V(MM(OX + x), MM(OY + y))
def track(net, a, c):
    t = pcbnew.PCB_TRACK(b); t.SetStart(pt(*a)); t.SetEnd(pt(*c)); t.SetWidth(MM(0.25 if net.GetNetname() == "P3V3" else 0.2))
    t.SetLayer(pcbnew.F_Cu); t.SetNet(net); t.SetLocked(True); b.Add(t)
def via(net, x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pt(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetNet(net); v.SetLocked(True); b.Add(v)
n = 0
for p in u.Pads():
    try: num = int(p.GetNumber())
    except ValueError: continue
    if num > 39 or p.GetNetname() in SKIP: continue
    x = ToMM(p.GetPosition().x) - OX; y = ToMM(p.GetPosition().y) - OY
    w = ToMM(p.GetBoundingBox().GetWidth()); h = ToMM(p.GetBoundingBox().GetHeight())
    d = 0.75 if num % 2 else 1.6
    if num <= 14:   vp = (x - w / 2 - d, y)
    elif num <= 26: vp = (x, y + h / 2 + d)
    else:           vp = (x + w / 2 + d, y)
    track(p.GetNet(), (x, y), vp); via(p.GetNet(), *vp); n += 1
pcbnew.SaveBoard(sys.argv[2], b); print("esp dogbones:", n)
