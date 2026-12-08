import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1])
for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
    c=f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    try: bb=c.BBox(); v=[bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()]
    except Exception: bb=f.GetBoundingBox(False,False); v=[bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()]
    print(f.GetReference(),"B" if f.IsFlipped() else "F",[round(pcbnew.ToMM(x)-100,2) for x in v])
