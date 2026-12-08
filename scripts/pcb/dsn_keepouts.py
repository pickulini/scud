# dsn_keepouts.py <board.kicad_pcb> <file.dsn>: запретные зоны из посадочных мест (rule areas) -> keepout на всех слоях в DSN
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); f = sys.argv[2]; t = open(f).read()
ins = ""; n = 0
for fp in b.GetFootprints():
    if fp.GetReference() == "U1": continue        # антенна WROOM уже передаётся правильно
    for z in fp.Zones():
        if not z.GetIsRuleArea(): continue
        o = z.Outline().COutline(0)
        pts = "  ".join("%d %d" % (round(pcbnew.ToMM(o.CPoint(i).x) * 1000), -round(pcbnew.ToMM(o.CPoint(i).y) * 1000)) for i in list(range(o.PointCount())) + [0])
        ins += '    (keepout "ko%d" (polygon signal 0  %s))\n' % (n, pts); n += 1
k = t.index("    (via "); t = t[:k] + ins + t[k:]; open(f, "w").write(t); print("keepouts", n)
