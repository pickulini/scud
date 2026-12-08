# rip_nets.py <in> <out> NET[,NET...] [x0 y0 x1 y1]: снять незаблокированные дорожки/переходные цепей (опционально — только в окне)
import sys, pcbnew
from pcbnew import ToMM
b = pcbnew.LoadBoard(sys.argv[1]); nets = set(sys.argv[3].split(",")); O = 100.0
box = list(map(float, sys.argv[4:8])) if len(sys.argv) >= 8 else None
rm = 0
for t in list(b.GetTracks()):
    if t.IsLocked() or t.GetNetname() not in nets: continue
    pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
    if box and not any(box[0] <= ToMM(p.x) - O <= box[2] and box[1] <= ToMM(p.y) - O <= box[3] for p in pts): continue
    b.Remove(t); rm += 1
pcbnew.SaveBoard(sys.argv[2], b); print("ripped", rm)
