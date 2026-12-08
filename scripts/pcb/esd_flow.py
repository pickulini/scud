# esd_flow.py <in> <out>: перемычки «проходной» разводки TPD4E05U06 (пады 1-10, 2-9, 4-7, 5-6 одной цепи) по B
import sys, pcbnew
from pcbnew import FromMM as MM
b = pcbnew.LoadBoard(sys.argv[1]); n = 0
for ref in ("U9", "U10", "U11"):
    fp = b.FindFootprintByReference(ref); pads = {p.GetNumber(): p for p in fp.Pads()}
    for a, c in (("1", "10"), ("2", "9"), ("4", "7"), ("5", "6")):
        pa, pc = pads[a], pads[c]
        t = pcbnew.PCB_TRACK(b); t.SetStart(pa.GetPosition()); t.SetEnd(pc.GetPosition()); t.SetWidth(MM(0.2))
        t.SetLayer(pcbnew.B_Cu); t.SetNet(pa.GetNet()); t.SetLocked(True); b.Add(t); n += 1
pcbnew.SaveBoard(sys.argv[2], b); print("esd flow links", n)
