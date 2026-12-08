# prot_route.py <in> <out>: защита гнезда Flipper — ручная расстановка и разводка (rev3c).
# RN (4x100 Ом) и TPD4E05U06 повёрнуты на 90° (выводы рядами вдоль X), стоят столбиком над выводами J4;
# сигналы идут сверху вниз: RN -> TVS (проходная разводка) -> веером к выводам J4. GND TVS — переходное под сборкой.
# Перед этим снимается незаблокированная разводка в нижней правой зоне (B) и у защитных цепей.
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
P = lambda x, y: V(MM(O + x), MM(O + y))
mm = lambda p: (ToMM(p.x) - O, ToMM(p.y) - O)
# группы: (ref RN, ref TVS, центр X, [(сигнал МК, сигнал J, тип, сторона зазора)]) — порядок слева направо
GROUPS = [("RN3", "U11", 27.4, [("I2C_SCL", "J_SCL", "r2", -1), ("FP_PC3", "J_PC3", "r1", 0), ("I2C_SDA", "J_SDA", "r2", -1), ("CC_GDO0", "J_PB2", "r1", 0)]),
          ("RN2", "U10", 33.1, [("FP_UART_RX", "J_RX", "r2", -1), ("SPI_SCK", "J_SCK", "r1", 0), ("CC_CS", "J_PA4", "r1", 0), ("FP_UART_TX", "J_TX", "r2", 1)]),
          ("RN1", "U9", 38.8, [("SPI_MISO", "J_MISO", "r1", 0), ("FP_SIO", "J_SIO", "r2", 1), ("SPI_MOSI", "J_MOSI", "r1", 0), ("FP_SWC", "J_SWC", "r2", -1)])]
YR, YE, YV = 53.6, 55.6, 57.0
prot = {"OWIRE", "J_OWIRE"}
for _, _, _, g in GROUPS:
    for a, j, _, _ in g: prot.update((a, j))
NETS = {}
TODO = []      # отложенное добавление: сначала все операции с посадочными местами, потом удаление, потом дорожки
def path(net, pts, w=0.2):
    NETS.setdefault(net, b.FindNet(net)); TODO.append(("T", net, pts, w))
def via(net, x, y):
    NETS.setdefault(net, b.FindNet(net)); TODO.append(("V", net, (x, y), 0.6))
J4 = b.FindFootprintByReference("J4")
def jpin(net):
    for p in J4.Pads():
        if p.GetNetname() == net: return mm(p.GetPosition())
    raise KeyError(net)
def cols(fp):
    c = {}
    for p in fp.Pads():
        x, y = mm(p.GetPosition()); c.setdefault(round(x, 2), []).append((y, p))
    return [sorted(c[k], key=lambda e: e[0]) for k in sorted(c)]
for rref, eref, xg, g in GROUPS:
    rn = b.FindFootprintByReference(rref); es = b.FindFootprintByReference(eref)
    rn.SetPosition(P(xg, YR)); rn.SetOrientationDegrees(90); es.SetPosition(P(xg, YE)); es.SetOrientationDegrees(90)
    rc = cols(rn); ec = cols(es); assert len(rc) == 4 and len(ec) == 5, (rref, len(rc), len(ec))
    ecs = [ec[0], ec[1], ec[3], ec[4]]; mid = ec[2]
    for (top, bot), (a, j, kind, side) in zip(rc, g):
        top[1].SetNet(b.FindNet(a)); bot[1].SetNet(b.FindNet(j))
    for col, (a, j, kind, side) in zip(ecs, g):
        for _, p in col: p.SetNet(b.FindNet(j))
    for _, p in mid: p.SetNet(b.FindNet("GND"))
    for (top, bot), col, (a, j, kind, side) in zip(rc, ecs, g):
        xr, yrb = mm(bot[1].GetPosition()); xe, yet = mm(col[0][1].GetPosition()); _, yeb = mm(col[1][1].GetPosition())
        d = abs(xe - xr)
        path(j, [(xr, yrb), (xr, yrb + 0.4), (xe, yrb + 0.4 + d), (xe, yet), (xe, yeb)])
        tx, ty = jpin(j); y0 = yeb + 0.31
        if kind == "r1":
            path(j, [(xe, yeb), (xe, y0), (tx, y0 + abs(tx - xe)), (tx, ty)])
        else:
            gx = tx + 1.27 * side
            path(j, [(xe, yeb), (xe, y0), (gx, y0 + abs(gx - xe)), (gx, ty), (tx, ty)])
    xm, ymt = mm(mid[0][1].GetPosition()); _, ymb = mm(mid[1][1].GetPosition())
    path("GND", [(xm, ymt), (xm, ymb), (xm, YV)], 0.2); via("GND", xm, YV)
# 1-Wire: R50 вертикально, J_OWIRE вниз к J4 через зазор слева от вывода; TVS D6 сбоку
r50 = b.FindFootprintByReference("R50"); r50.SetPosition(P(22.95, YR)); r50.SetOrientationDegrees(90)
tx, ty = jpin("J_OWIRE")
pp = sorted(((mm(p.GetPosition())[1], p) for p in r50.Pads()), key=lambda e: e[0])
pp[0][1].SetNet(b.FindNet("OWIRE")); pp[1][1].SetNet(b.FindNet("J_OWIRE"))
xo, yo = mm(pp[1][1].GetPosition()); gx = tx - 1.27
path("J_OWIRE", [(xo, yo), (gx, yo + abs(gx - xo)), (gx, ty), (tx, ty)])
d6 = b.FindFootprintByReference("D6"); d6.SetPosition(P(21.9, 55.8)); d6.SetOrientationDegrees(0)
dp = {p.GetNetname(): p for p in d6.Pads()}
if mm(dp["J_OWIRE"].GetPosition())[0] < mm(dp["GND"].GetPosition())[0]: d6.SetOrientationDegrees(180)
dp = {p.GetNetname(): p for p in d6.Pads()}
xj, yj = mm(dp["J_OWIRE"].GetPosition()); path("J_OWIRE", [(xj, yj), (gx, yj)])
b.FindFootprintByReference("C70").SetPosition(P(20.4, 55.2))
b.FindFootprintByReference("C71").SetPosition(P(43.2, 55.6))
BOX = (20.0, 51.5, 44.0, 62.6)
zap = [z for z in b.Zones() if z.GetNetname() == "P3V3"]
for z in zap: b.Remove(z)
rm = 0
for t in list(b.GetTracks()):
    if t.IsLocked(): continue
    pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
    xy = [mm(p) for p in pts]
    inb = any(BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3] for x, y in xy)
    near = False
    if t.GetClass() != "PCB_VIA" and len(xy) == 2:
        (x1, y1), (x2, y2) = xy
        for kind, net, data, w in TODO:
            if kind != "V": continue
            px, py = data; dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
            u = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
            if ((px - x1 - u * dx) ** 2 + (py - y1 - u * dy) ** 2) ** 0.5 < 0.75 and t.GetNetname() != net: near = True
    if near or (t.GetNetname() in prot and any(y > 47 for _, y in xy)) or (inb and (t.GetClass() == "PCB_VIA" or t.GetLayer() == pcbnew.B_Cu)):
        b.Remove(t); rm += 1
for kind, net, data, w in TODO:
    n = NETS[net]
    if kind == "V":
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(*data)); v.SetWidth(MM(w)); v.SetDrill(MM(0.3)); v.SetNet(n); v.SetLocked(True); b.Add(v)
        continue
    for a, c in zip(data, data[1:]):
        if abs(a[0] - c[0]) < 1e-4 and abs(a[1] - c[1]) < 1e-4: continue
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(pcbnew.B_Cu); t.SetNet(n); t.SetLocked(True); b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("prot routed; removed", rm)
