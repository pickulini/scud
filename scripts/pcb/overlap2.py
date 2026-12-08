import pcbnew, sys, itertools
b = pcbnew.LoadBoard(sys.argv[1])
fps = list(b.GetFootprints())
def side(fp): return "B" if fp.IsFlipped() else "F"
def bb(fp): return fp.GetBoundingBox(False, False)
ov = []
for a, c in itertools.combinations(fps, 2):
    if side(a) != side(c): continue
    ba, bc = bb(a), bb(c)
    ix = min(ba.GetRight(), bc.GetRight()) - max(ba.GetLeft(), bc.GetLeft())
    iy = min(ba.GetBottom(), bc.GetBottom()) - max(ba.GetTop(), bc.GetTop())
    o = min(pcbnew.ToMM(ix), pcbnew.ToMM(iy))
    if o > -0.25:   # перекрытие или зазор < 0.25мм
        ov.append((round(o,2), a.GetReference(), c.GetReference(), side(a)))
ov.sort(reverse=True)
print("OVERLAPS/too-close (gap_mm<0.25):")
for o in ov: print("  ", o)
print("total", len(ov))
