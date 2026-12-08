# fanout_esp.py <in> <out>: «собачьи кости» для сигнальных площадок ESP32-S3-MINI (U1):
# короткий отвод от площадки наружу и переходное (в шахматном порядке, два ряда), всё заблокировано.
# Так все сигналы ESP сразу уходят на In2/B, а верхний слой у модуля остаётся свободным.
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); OX = OY = 100.0
SKIP = {"", "GND", "ESP_IO0", "ESP_EN"}          # локальные цепи (RC сброса/загрузки) остаются на F
u = b.FindFootprintByReference("U1")
def pt(x, y): return V(MM(OX + x), MM(OY + y))
def track(net, a, c):
    t = pcbnew.PCB_TRACK(b); t.SetStart(pt(*a)); t.SetEnd(pt(*c)); t.SetWidth(MM(0.2))
    t.SetLayer(pcbnew.F_Cu); t.SetNet(net); t.SetLocked(True); b.Add(t)
def via(net, x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pt(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetNet(net); v.SetLocked(True); b.Add(v)
n = 0
for p in u.Pads():
    try: num = int(p.GetNumber())
    except ValueError: continue
    if num > 45 or p.GetNetname() in SKIP: continue
    x = ToMM(p.GetPosition().x) - OX; y = ToMM(p.GetPosition().y) - OY
    w = ToMM(p.GetBoundingBox().GetWidth()); h = ToMM(p.GetBoundingBox().GetHeight())
    alt = num % 2
    if num <= 15:            # левый столбец -> влево
        edge = (x - w / 2, y); vp = (x - w / 2 - (0.75 if alt else 1.6), y)
    elif num <= 30:          # нижний ряд -> вниз
        edge = (x, y + h / 2); vp = (x, y + h / 2 + (0.75 if alt else 1.6))
    else:                    # правый столбец -> вправо
        edge = (x + w / 2, y); vp = (x + w / 2 + (0.75 if alt else 1.6), y)
    track(p.GetNet(), (x, y), vp); via(p.GetNet(), *vp); n += 1
pcbnew.SaveBoard(sys.argv[2], b); print("esp dogbones:", n)
