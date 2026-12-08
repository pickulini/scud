import pcbnew, sys, itertools
b = pcbnew.LoadBoard(sys.argv[1])
fps = list(b.GetFootprints())
def bb(fp):
    cy = fp.GetCourtyard(pcbnew.F_Cu)
    if not cy.OutlineCount(): cy = fp.GetCourtyard(pcbnew.B_Cu)
    r = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False, False)
    return r
def side(fp): return "B" if fp.IsFlipped() else "F"
ov = []
for a, c in itertools.combinations(fps, 2):
    if side(a) != side(c): continue
    ba, bc = bb(a), bb(c)
    if ba.Intersects(bc):
        ix = min(ba.GetRight(), bc.GetRight()) - max(ba.GetLeft(), bc.GetLeft())
        iy = min(ba.GetBottom(), bc.GetBottom()) - max(ba.GetTop(), bc.GetTop())
        ov.append((round(pcbnew.ToMM(min(ix, iy)), 2), a.GetReference(), c.GetReference(), side(a)))
ov.sort(reverse=True)
print("OVERLAPS (overlap_mm, refA, refB, side):")
for o in ov: print(" ", o)
print("total", len(ov))
# positions
print("POSITIONS:")
for fp in sorted(fps, key=lambda f:f.GetReference()):
    p = fp.GetPosition()
    print("  %-5s %s (%.1f,%.1f) rot=%d" % (fp.GetReference(), side(fp), pcbnew.ToMM(p.x)-100, pcbnew.ToMM(p.y)-100, fp.GetOrientationDegrees()))
