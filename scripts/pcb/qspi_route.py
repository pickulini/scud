# qspi_route.py <in> <out>: ручная разводка QSPI RP2040 -> W25Q16 (U7 повёрнут на 90°), P3V3 флеша,
# внутренняя перемычка DVDD 50<->45 и GND-переходное под флешем. Дорожки заблокированы (Freerouting их не трогает).
import sys, pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); OX = OY = 100.0
F = pcbnew.F_Cu
def pt(x, y): return V(MM(OX + x), MM(OY + y))
def path(net, pts, w=0.2):
    n = b.FindNet(net)
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(pt(*a)); t.SetEnd(pt(*c)); t.SetWidth(MM(w))
        t.SetLayer(F); t.SetNet(n); t.SetLocked(True); b.Add(t)
def via(net, x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pt(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
PO = 15.078   # внешний край падов RP2040 (нижний ряд)
PI = 14.198   # внутренний край
TOP, BOT = 16.225, 19.975   # верхний край верхнего ряда U7 / нижний край нижнего ряда
# левая группа -> верхний ряд U7 (35.9 / 36.4 / 36.9)
path("QSPI_SD3",  [(36.0, PO), (36.0, TOP)])   # входит в пад 35.9 с краю
path("QSPI_SCLK", [(36.4, PO), (36.4, TOP)])
path("QSPI_SD0",  [(36.8, PO), (36.8, TOP)])   # входит в пад 36.9 с краю
# правая группа: вниз справа от U7, под нижним рядом -> пады (36.4 / 35.9 / 35.4)
path("QSPI_SD2",  [(37.2, PO), (37.2, 15.56), (37.4, 15.76), (37.4, 20.35), (36.4, 20.35), (36.4, BOT)])
path("QSPI_SD1",  [(37.6, PO), (37.6, 15.43), (37.8, 15.63), (37.8, 20.75), (35.9, 20.75), (35.9, BOT)])
path("QSPI_SS",   [(38.0, PO), (38.0, 15.30), (38.2, 15.50), (38.2, 21.15), (35.4, 21.15), (35.4, BOT)])
# питание флеша от IOVDD (49, 48) и C49
path("P3V3", [(35.2, PO), (35.2, 15.4), (35.4, 15.6), (35.4, TOP)])
path("P3V3", [(34.8, PO), (34.8, 15.4), (35.2, 15.4)])
path("P3V3", [(34.4, 16.92), (35.4, 16.92)])
# DVDD: вывод 50 соединён с 45 по внутренней стороне (между падами и EP)
path("DVDD", [(35.6, PI), (35.6, 13.75), (33.6, 13.75), (33.6, PI)])
# DVDD вывод 23 (верхний ряд, x 34.8) -> по внутреннему кольцу слева от EP -> к перемычке 45/50
path("DVDD", [(34.8, 8.202), (34.8, 8.85), (33.1, 8.85), (33.1, 13.75), (33.6, 13.75)])
# TESTEN (вывод 19, GND) -> на центральную площадку
path("GND", [(36.4, 8.202), (36.4, 9.6)])
# GND флеша: пад 4 -> переходное под корпусом -> EP
path("GND", [(36.9, 19.075), (36.9, 18.6), (36.6, 18.6), (36.6, 18.1)])
via("GND", 36.6, 18.6)
pcbnew.SaveBoard(sys.argv[2], b); print("qspi routed")
