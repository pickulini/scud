# rip.py <in> <out> NET x0 y0 x1 y1 [layer]: снять незаблокированные дорожки/переходные цепи NET,
# целиком лежащие в прямоугольнике (координаты платы, мм, без смещения 100).
import sys, pcbnew
from pcbnew import ToMM
b = pcbnew.LoadBoard(sys.argv[1]); out = sys.argv[2]; net = sys.argv[3]
x0, y0, x1, y1 = map(float, sys.argv[4:8]); lay = sys.argv[8] if len(sys.argv) > 8 else None
inb = lambda p: x0 <= ToMM(p.x) - 100 <= x1 and y0 <= ToMM(p.y) - 100 <= y1
rm = [t for t in b.GetTracks() if t.GetNetname() == net and not t.IsLocked() and inb(t.GetStart()) and inb(t.GetEnd())
      and (lay is None or t.Type() == pcbnew.PCB_VIA_T or b.GetLayerName(t.GetLayer()) == lay)]
for t in rm: b.Remove(t)
pcbnew.SaveBoard(out, b); print("ripped", len(rm))
