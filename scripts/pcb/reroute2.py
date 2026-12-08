# -*- coding: utf-8 -*-
# Снять цепь целиком и проложить заново A* (F/In1/B) с пространственным индексом.
# reroute_net.py <in> <out> NET [NET...]
import sys, math, heapq, collections
import pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V

b = pcbnew.LoadBoard(sys.argv[1]); OUT = sys.argv[2]; NETS = sys.argv[3:]
SIG = [l for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu) if b.GetLayerType(l) == pcbnew.LT_SIGNAL]
print('routing layers:', [b.GetLayerName(l) for l in SIG])
POWER = {'GND','P3V3','VSYS','VBAT','VBUS','P5V','BM','SW33A','SW33B','SW5N','TANK','DRV_OUT'}
TW = MM(0.25); CLR = MM(0.205); VD = MM(0.6); VH = MM(0.3); STEP = MM(0.25); CELL = MM(2.0)
edge = b.GetBoardEdgesBoundingBox()

def build_index(netcode):
    idx = {l: collections.defaultdict(list) for l in SIG}; holes = []; vias = []
    def put(l, bb, shp):
        for cx in range(int(bb.GetLeft() // CELL) - 1, int(bb.GetRight() // CELL) + 2):
            for cy in range(int(bb.GetTop() // CELL) - 1, int(bb.GetBottom() // CELL) + 2):
                idx[l][(cx, cy)].append((bb, shp))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.HasHole(): holes.append(p)
            if p.GetNetCode() == netcode: continue
            for l in SIG:
                if p.IsOnLayer(l): put(l, p.GetBoundingBox(), p.GetEffectiveShape(l))
        for it in fp.GraphicalItems():
            if it.GetClass() in ("PCB_SHAPE", "FP_SHAPE") and it.GetLayer() in SIG:
                put(it.GetLayer(), it.GetBoundingBox(), it.GetEffectiveShape(it.GetLayer()))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T: vias.append(t)
        if t.GetNetCode() == netcode: continue
        for l in SIG:
            if t.IsOnLayer(l): put(l, t.GetBoundingBox(), t.GetEffectiveShape(l))
    keep = [z for z in list(b.Zones()) + [z for fp in b.GetFootprints() for z in fp.Zones()]
            if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias())]
    return idx, holes, vias, keep

def near(idx, l, x0, y0, x1, y1):
    seen = set()
    for cx in range(int(min(x0, x1) // CELL), int(max(x0, x1) // CELL) + 1):
        for cy in range(int(min(y0, y1) // CELL), int(max(y0, y1) // CELL) + 1):
            for it in idx[l].get((cx, cy), ()):
                if id(it) not in seen:
                    seen.add(id(it)); yield it

def bbox_near(bb, a, c, m=MM(1.5)):
    return not (bb.GetRight() < min(a.x, c.x) - m or bb.GetLeft() > max(a.x, c.x) + m or bb.GetBottom() < min(a.y, c.y) - m or bb.GetTop() > max(a.y, c.y) + m)

def inside(pt, m=MM(0.6)):
    return edge.GetLeft() + m < pt.x < edge.GetRight() - m and edge.GetTop() + m < pt.y < edge.GetBottom() - m

def seg_ok(I, l, a, c):
    idx, holes, vias, keep = I
    if not (inside(a) and inside(c)): return False
    shp = pcbnew.SHAPE_SEGMENT(a, c, TW)
    for bb, s in near(idx, l, a.x, a.y, c.x, c.y):
        if s.Collide(shp, CLR): return False
    for hp in holes:
        hb = hp.GetBoundingBox()
        if bbox_near(hb, a, c) and hp.GetEffectiveHoleShape().Collide(shp, MM(0.3)): return False
    for z in keep:
        if z.IsOnLayer(l) and (z.Outline().Contains(a) or z.Outline().Contains(c)): return False
    return True

def via_ok(I, pt, newvias):
    idx, holes, vias, keep = I
    if not inside(pt, MM(0.8)): return False
    circ = pcbnew.SHAPE_CIRCLE(pt, VD // 2)
    for l in SIG:
        for bb, s in near(idx, l, pt.x, pt.y, pt.x, pt.y):
            if s.Collide(circ, CLR): return False
    for p in holes:
        if (p.GetPosition() - pt).EuclideanNorm() < VD // 2 + max(p.GetDrillSize().x, p.GetDrillSize().y) // 2 + MM(0.3): return False
    for v in vias:
        if (v.GetPosition() - pt).EuclideanNorm() < VD + MM(0.3): return False
    for v in newvias:
        if (v - pt).EuclideanNorm() < VD + MM(0.3): return False
    for z in keep:
        if z.Outline().Contains(pt): return False
    return True

def astar(I, start, sl, goal, gl, win, limit=400000):
    x0, y0, x1, y1 = win
    snap = lambda p: (round((p.x - x0) / STEP), round((p.y - y0) / STEP))
    pos = lambda ix, iy: V(int(x0 + ix * STEP), int(y0 + iy * STEP))
    nx = int((x1 - x0) / STEP) + 1; ny = int((y1 - y0) / STEP) + 1
    sg, gg = snap(start), snap(goal)
    D8 = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
    best = {}; prev = {}; q = []
    for l in sl: n = (sg[0], sg[1], l); best[n] = 0; heapq.heappush(q, (0, n))
    h = lambda n: math.hypot(n[0] - gg[0], n[1] - gg[1])
    cnt = 0; vcache = {}
    while q:
        f, n = heapq.heappop(q)
        ix, iy, l = n
        if (ix, iy) == gg and l in gl:
            path = [n]
            while path[-1] in prev: path.append(prev[path[-1]])
            return path[::-1]
        cnt += 1
        if cnt > limit: return None
        g = best[n]; P = start if (ix, iy) == sg else pos(ix, iy)
        for dx, dy in D8:
            jx, jy = ix + dx, iy + dy
            if not (0 <= jx < nx and 0 <= jy < ny): continue
            Q = goal if (jx, jy) == gg else pos(jx, jy)
            m = (jx, jy, l); ng = g + math.hypot(dx, dy) * (1.0 if l != pcbnew.B_Cu else 1.05)
            if ng < best.get(m, 1e18) and seg_ok(I, l, P, Q):
                best[m] = ng; prev[m] = n; heapq.heappush(q, (ng + h(m), m))
        if (ix, iy) not in (sg, gg):
            key = (ix, iy)
            if key not in vcache: vcache[key] = via_ok(I, P, [])
            if vcache[key]:
                for l2 in SIG:
                    if l2 == l: continue
                    m = (ix, iy, l2); ng = g + 10
                    if ng < best.get(m, 1e18):
                        best[m] = ng; prev[m] = n; heapq.heappush(q, (ng + h(m), m))
    return None

def build(net, path, start, goal, win):
    x0, y0 = win[0], win[1]
    pos = lambda ix, iy: V(int(x0 + ix * STEP), int(y0 + iy * STEP))
    pts = [((start if i == 0 else goal if i == len(path) - 1 else pos(ix, iy)), l) for i, (ix, iy, l) in enumerate(path)]
    # склеить коллинеарные
    nt = nv = 0
    i = 0
    while i < len(pts) - 1:
        (a, la), (c, lc) = pts[i], pts[i + 1]
        if la != lc:
            v = pcbnew.PCB_VIA(b); v.SetPosition(a); v.SetWidth(VD); v.SetDrill(VH)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net); b.Add(v); nv += 1; i += 1; continue
        j = i + 1
        while j + 1 < len(pts) and pts[j + 1][1] == la:
            d1 = (pts[j][0].x - a.x, pts[j][0].y - a.y); d2 = (pts[j + 1][0].x - pts[j][0].x, pts[j + 1][0].y - pts[j][0].y)
            if d1[0] * d2[1] - d1[1] * d2[0] == 0: j += 1
            else: break
        c = pts[j][0]
        if a != c:
            t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(TW); t.SetLayer(la); t.SetNet(net); b.Add(t); nt += 1
        i = j
    return nt, nv

ok_all = True
for NET in NETS:
    TW = MM(0.3) if NET in POWER else MM(0.25)
    pads = [(fp.GetReference(), p) for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname() == NET]
    if len(pads) < 2: print(NET, "skip (<2 pads)"); continue
    old = [t for t in b.GetTracks() if t.GetNetname() == NET]
    net = pads[0][1].GetNet()
    pads.sort(key=lambda rp: (rp[1].GetPosition().y, rp[1].GetPosition().x))
    # прокладываем, не трогая старые дорожки (своя цепь не препятствие), добавленное копим
    added = []; ok = True
    I = build_index(net.GetNetCode())
    for k in range(len(pads) - 1):
        pa, pb = pads[k][1], pads[k + 1][1]
        sa = [l for l in SIG if pa.IsOnLayer(l)]; sb = [l for l in SIG if pb.IsOnLayer(l)]
        A, B = pa.GetPosition(), pb.GetPosition()
        win = (min(A.x, B.x) - MM(6), min(A.y, B.y) - MM(6), max(A.x, B.x) + MM(6), max(A.y, B.y) + MM(6))
        path = astar(I, A, sa, B, sb, win)
        if not path: ok = False; print(NET, "FAILED at", pads[k][0] + "." + pa.GetNumber(), "->", pads[k + 1][0] + "." + pb.GetNumber()); break
        before = set(id(t) for t in b.GetTracks())
        r = build(net, path, A, B, win)
        added += [t for t in b.GetTracks() if id(t) not in before]
        print(NET, pads[k][0] + "." + pa.GetNumber(), "->", pads[k + 1][0] + "." + pb.GetNumber(), "tracks/vias", r)
    if ok:
        for t in old: b.Remove(t)
    else:
        for t in [t for t in b.GetTracks() if t.GetNetname() == NET and t not in old]: b.Remove(t)
        ok_all = False

f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard(OUT, b); print("saved", OUT, "all ok" if ok_all else "partial")
