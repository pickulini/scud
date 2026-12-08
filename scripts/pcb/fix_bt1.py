# fix_bt1.py <in> <out>: курьяд площадок аккумулятора BT1 — с запасом 0.1 мм (не пересекается с M2 у H1); убрать
# переходное GND с узкой перемычкой к экрану SD1 (41.22, 44.23), если указано
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
fp = b.FindFootprintByReference("BT1")
for g in list(fp.GraphicalItems()):
    if g.GetLayer() == pcbnew.F_CrtYd: fp.Remove(g)
c = fp.GetPosition(); hw, hh = 1.6 / 2 + 0.5 + 0.1, 0.5 + 0.1
s = pcbnew.PCB_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(MM(0.05))
s.SetStart(V(c.x - MM(hw), c.y - MM(hh))); s.SetEnd(V(c.x + MM(hw), c.y + MM(hh))); fp.Add(s)
pcbnew.SaveBoard(sys.argv[2], b); print("bt1 courtyard ok")
