# stitch.py <in> <out> [step_mm]: GND-сшивка. Переходное 0.6/0.3 в узлах сетки там, где точка лежит
# в залитой GND и на F.Cu, и на B.Cu, In2.Cu свободен, нет запретных зон и чужой меди рядом.
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); OUT = sys.argv[2]
STEP = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
gnd = b.FindNet("GND"); GC = gnd.GetNetCode()
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
R = MM(0.3); CLR = MM(0.25)
zf = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetCode() == GC]
def filled(layer, p):
    for z in zf:
        if z.IsOnLayer(layer) and z.GetFilledPolysList(layer).Contains(p, -1, MM(0.35)):
            # Contains с запасом: точка должна быть внутри заливки минимум на 0.35 мм
            return True
    return False
def inside_strict(layer, p):
    pts = [p] + [V(p.x + dx, p.y + dy) for dx, dy in ((R + MM(0.1), 0), (-R - MM(0.1), 0), (0, R + MM(0.1)), (0, -R - MM(0.1)))]
    return all(filled(layer, q) for q in pts)
rule = [z for z in b.Zones() if z.GetIsRuleArea()]
for fp in b.GetFootprints(): rule += [z for z in fp.Zones() if z.GetIsRuleArea()]
def in_rule(p):
    return any(z.GetDoNotAllowVias() and z.Outline().Contains(p) for z in rule)
via_shape = lambda p: pcbnew.SHAPE_CIRCLE(p, R)
tracks = list(b.GetTracks())
pads = [pd for fp in b.GetFootprints() for pd in fp.Pads()]
def clear(p):
    s = via_shape(p)
    for t in tracks:
        if t.GetNetCode() == GC and t.Type() != pcbnew.PCB_VIA_T: continue
        if t.Type() == pcbnew.PCB_VIA_T:
            if (t.GetPosition() - p).EuclideanNorm() < MM(1.2): return False
            continue
        if t.GetEffectiveShape().Collide(s, CLR): return False
    for pd in pads:
        if pd.HasHole() and pd.GetEffectiveHoleShape().Collide(s, MM(0.4)): return False
        for L in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu):
            if pd.IsOnLayer(L) and pd.GetNetCode() != GC and pd.GetEffectiveShape(L).Collide(s, CLR): return False
    return True
bb = b.GetBoardEdgesBoundingBox(); n = 0
y = bb.GetTop() + MM(1.2)
while y < bb.GetBottom() - MM(1.2):
    x = bb.GetLeft() + MM(1.2)
    while x < bb.GetRight() - MM(1.2):
        p = V(int(x), int(y))
        if not in_rule(p) and inside_strict(pcbnew.F_Cu, p) and inside_strict(pcbnew.B_Cu, p) and clear(p):
            v = pcbnew.PCB_VIA(b); v.SetPosition(p); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd)
            b.Add(v); tracks.append(v); n += 1
        x += MM(STEP)
    y += MM(STEP)
f.Fill(b.Zones())
pcbnew.SaveBoard(OUT, b); print("stitch vias:", n)
