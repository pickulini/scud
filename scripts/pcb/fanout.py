# -*- coding: utf-8 -*-
# Фанаут SMD-падов цепей полигонов (GND/P3V3) к внутренним слоям: короткая дорожка + переходное.
# Для больших падов (EP) — переходные прямо в паде.
# Запуск: fanout.py <board.kicad_pcb> NET1,NET2
import sys, math
import pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V

path = sys.argv[1]
nets = sys.argv[2].split(",")
INWARD = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else []
SKIP = sys.argv[4].split(",") if len(sys.argv) > 4 else []
b = pcbnew.LoadBoard(path)
VIA_D, VIA_H = MM(0.6), MM(0.3)
TW = MM(0.3)
CLR = MM(0.2)
EDGE = MM(0.6)

edge = b.GetBoardEdgesBoundingBox()
# препятствия: пады, дорожки, переходные, отверстия, rule areas
ALLZ = list(b.Zones())
for _fp in b.GetFootprints():
    ALLZ += list(_fp.Zones())
def _in_keepout(pt):
    for z in ALLZ:
        if z.GetIsRuleArea() and (z.GetDoNotAllowVias() or z.GetDoNotAllowTracks()):
            if z.Outline().Contains(pcbnew.VECTOR2I(pt)):
                return True
    return False

def keepout_hit(pt, r=None):
    r = r if r is not None else VIA_D // 2 + MM(0.05)
    pts = [pt] + [V(int(pt.x + r * math.cos(a * math.pi / 4)), int(pt.y + r * math.sin(a * math.pi / 4))) for a in range(8)]
    return any(_in_keepout(q) for q in pts)

def seg_keepout(a, c, w):
    L = (c - a).EuclideanNorm(); n = max(2, int(L / MM(0.1)))
    for i in range(n + 1):
        q = V(int(a.x + (c.x - a.x) * i / n), int(a.y + (c.y - a.y) * i / n))
        if keepout_hit(q, w // 2 + MM(0.05)):
            return True
    return False

added_vias = []

def collides(shape, layer, netcode, extra=0):
    # shape: SHAPE (effective). проверяем пады, дорожки, переходные, графику копии футпринтов
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetCode() == netcode and netcode > 0:
                continue
            if not pd.IsOnLayer(layer) and not pd.HasHole():
                continue
            if pd.HasHole():
                hs = pd.GetEffectiveHoleShape()
                if hs.Collide(shape, MM(0.3) + extra):
                    return True
            if pd.IsOnLayer(layer):
                if pd.GetEffectiveShape(layer).Collide(shape, CLR + extra):
                    return True
        for it in fp.GraphicalItems():
            if it.GetLayer() == layer and it.GetClass() in ("PCB_SHAPE", "FP_SHAPE"):
                if it.GetEffectiveShape(layer).Collide(shape, CLR + extra):
                    return True
    for t in b.GetTracks():
        if t.GetNetCode() == netcode:
            continue
        if t.IsOnLayer(layer) and t.GetEffectiveShape(layer).Collide(shape, CLR + extra):
            return True
    return False

def via_ok(pt, netcode, own_pad):
    if not (edge.GetLeft() + EDGE < pt.x < edge.GetRight() - EDGE and edge.GetTop() + EDGE < pt.y < edge.GetBottom() - EDGE):
        return False
    if keepout_hit(pt):
        return False
    circ = pcbnew.SHAPE_CIRCLE(pt, VIA_D // 2)
    for ly in (pcbnew.F_Cu, pcbnew.B_Cu):
        if collides(circ, ly, netcode):
            return False
    # отверстие к отверстию
    for v in added_vias:
        if (v - pt).EuclideanNorm() < VIA_D + MM(0.25):
            return False
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and (t.GetPosition() - pt).EuclideanNorm() < VIA_D + MM(0.25):
            return False
    return True

def track_ok(a, c, layer, netcode):
    if seg_keepout(a, c, TW):
        return False
    seg = pcbnew.SHAPE_SEGMENT(a, c, TW)
    return not collides(seg, layer, netcode)

def add_via(pt, net):
    v = pcbnew.PCB_VIA(b); v.SetPosition(pt); v.SetWidth(VIA_D); v.SetDrill(VIA_H)
    v.SetViaType(pcbnew.VIATYPE_THROUGH) if hasattr(pcbnew, "VIATYPE_THROUGH") else None
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net); b.Add(v); added_vias.append(pt)

def add_track(a, c, layer, net):
    t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(TW); t.SetLayer(layer); t.SetNet(net); b.Add(t)

stat = {"ok": 0, "fail": [], "inpad": 0}
for fp in b.GetFootprints():
    for pd in fp.Pads():
        net = pd.GetNet()
        if net is None or net.GetNetname() not in nets:
            continue
        if pd.HasHole():
            continue  # THT соединяется с внутренними полигонами сам
        if pd.GetNumber() == "" or (fp.GetReference() + "." + pd.GetNumber()) in SKIP:
            continue
        layer = pcbnew.F_Cu if pd.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        sz = pd.GetSize()
        if pcbnew.ToMM(min(sz.x, sz.y)) >= 1.4:
            # переходные в паде (EP)
            bb = pd.GetBoundingBox()
            nx = max(1, int((ToMM(bb.GetWidth()) - 0.2) // 1.1)); ny = max(1, int((ToMM(bb.GetHeight()) - 0.2) // 1.1))
            nx = min(nx, 3); ny = min(ny, 3)
            cx, cy = pd.GetPosition().x, pd.GetPosition().y
            n = 0
            for i in range(nx):
                for j in range(ny):
                    pt = V(int(cx + (i - (nx - 1) / 2.0) * MM(1.1)), int(cy + (j - (ny - 1) / 2.0) * MM(1.1)))
                    if pd.GetEffectiveShape(layer).Collide(pcbnew.SHAPE_CIRCLE(pt, VIA_D // 2), -VIA_D // 2):
                        add_via(pt, net); n += 1
            if n:
                stat["inpad"] += 1; continue
        c = pd.GetPosition()
        fc = fp.GetPosition()
        base = math.atan2(c.y - fc.y, c.x - fc.x) if (c - fc).EuclideanNorm() > MM(0.2) else 0.0
        if fp.GetReference() in INWARD:
            base += math.pi
        half = max(sz.x, sz.y) / 2.0
        done = False
        for dist in (0.75, 1.0, 1.3, 1.7, 2.2, 2.8):
            for k in (0, 1, -1, 2, -2, 3, -3, 4):
                ang = base + k * math.pi / 4
                r = half + MM(dist)
                pt = V(int(c.x + r * math.cos(ang)), int(c.y + r * math.sin(ang)))
                if via_ok(pt, net.GetNetCode(), pd) and track_ok(c, pt, layer, net.GetNetCode()):
                    add_track(c, pt, layer, net); add_via(pt, net); done = True; break
            if done: break
        if done: stat["ok"] += 1
        else: stat["fail"].append(fp.GetReference() + "." + pd.GetNumber())

pcbnew.SaveBoard(path, b)
print("fanout ok:", stat["ok"], "in-pad:", stat["inpad"], "fail:", stat["fail"])
