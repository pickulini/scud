# -*- coding: utf-8 -*-
# Подготовка платы к трассировке: 4 слоя, контур, расстановка, отверстия, антенна, зоны, rule areas.
# Запуск (KiCad python): prep_board.py <cfg.json> <in.kicad_pcb> <out.kicad_pcb>
import sys, json, os, math
import pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V

FPROOT = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
cfg = json.load(open(sys.argv[1]))
board = pcbnew.LoadBoard(sys.argv[2])
OX, OY = cfg.get("origin", [100.0, 100.0])
W, H = cfg["size"]

def P(x, y): return V(MM(OX + x), MM(OY + y))

# ---------- слои ----------
board.SetCopperLayerCount(4)
for ln, nm in ((pcbnew.In1_Cu, "In1.Cu"), (pcbnew.In2_Cu, "In2.Cu")):
    board.SetLayerType(ln, pcbnew.LT_POWER)
ls = board.GetEnabledLayers()
ls.AddLayer(pcbnew.In1_Cu); ls.AddLayer(pcbnew.In2_Cu)
board.SetEnabledLayers(ls)

# ---------- очистить старое Edge.Cuts / зоны ----------
for d in list(board.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        board.Remove(d)
for z in list(board.Zones()):
    board.Remove(z)
for t in list(board.GetTracks()):
    board.Remove(t)

# ---------- контур (скруглённый прямоугольник) ----------
R = cfg.get("corner_r", 1.0)
def seg(a, b):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05)); board.Add(s)
def arc(c, start, ang):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(P(*c)); s.SetStart(P(*start)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.05)); board.Add(s)
seg((R, 0), (W - R, 0)); seg((W, R), (W, H - R)); seg((W - R, H), (R, H)); seg((0, H - R), (0, R))
arc((W - R, R), (W - R, 0), 90); arc((W - R, H - R), (W, H - R), 90)
arc((R, H - R), (R, H), 90); arc((R, R), (0, R), 90)

fps = {fp.GetReference(): fp for fp in board.GetFootprints()}

# ---------- антенна NFC (печатная петля, net-tie) ----------
def make_nfc_antenna(a):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(a["ref"]); fp.SetValue(a.get("value", "NFC_LOOP"))
    fp.SetFPID(pcbnew.LIB_ID("scud", "NFC_Loop_PCB"))
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    x0, y0, x1, y1 = a["rect"]; n = a["turns"]; w = a["width"]; p = w + a["space"]; g = a["gap"]
    cx = (x0 + x1) / 2.0
    board.Add(fp)
    fp.SetPosition(P(cx, y1 + a.get("feed_len", 2.5)))
    pts_all = []
    for k in range(n):
        d = k * p
        L, T, Rr, B = x0 + d, y0 + d, x1 - d, y1 - d
        pts = [(cx - g, B), (L, B), (L, T), (Rr, T), (Rr, B), (cx + g, B)]
        if k < n - 1:
            pts.append((cx - g, B - p))   # диагональ на следующий виток
        pts_all.append(pts)
    def cu_line(a_, b_, layer):
        s = pcbnew.PCB_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a_)); s.SetEnd(P(*b_)); s.SetLayer(layer); s.SetWidth(MM(w)); fp.Add(s)
    for pts in pts_all:
        for i in range(len(pts) - 1):
            cu_line(pts[i], pts[i + 1], pcbnew.F_Cu)
    feed_y = y1 + a.get("feed_len", 2.5)
    inner = (cx + g, y1 - (n - 1) * p)
    cu_line((cx - g, y1), (cx - g, feed_y), pcbnew.F_Cu)          # вывод 1
    a["_underpass"] = (inner, (cx + g, feed_y), w)                  # подныр к выводу 2 — дорожкой платы
    def pad(num, xy, tht):
        pd = pcbnew.PAD(fp); pd.SetNumber(num)
        if tht:
            pd.SetAttribute(pcbnew.PAD_ATTRIB_PTH); pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
            pd.SetSize(V(MM(0.9), MM(0.9))); pd.SetDrillSize(V(MM(0.4), MM(0.4)))
            pd.SetLayerSet(pcbnew.PAD.PTHMask())
        else:
            pd.SetAttribute(pcbnew.PAD_ATTRIB_SMD); pd.SetShape(pcbnew.PAD_SHAPE_RECT)
            pd.SetSize(V(MM(1.2), MM(1.2))); pd.SetLayerSet(pcbnew.PAD.SMDMask())
        pd.SetPosition(P(*xy)); fp.Add(pd); return pd
    pad("1", (cx - g, feed_y), False)
    pad("2", (cx + g, feed_y), True)
    pad("3", inner, True)
    fp.AddNetTiePadGroup("1,2,3")
    fps[a["ref"]] = fp
    return fp

if "nfc_antenna" in cfg:
    make_nfc_antenna(cfg["nfc_antenna"])

# ---------- монтажные отверстия ----------
for i, (x, y) in enumerate(cfg.get("holes", [])):
    fp = pcbnew.FootprintLoad(os.path.join(FPROOT, "MountingHole.pretty"), "MountingHole_3.2mm_M3")
    fp.SetReference("H%d" % (i + 1)); fp.SetValue("M3")
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    fp.Reference().SetVisible(False)
    board.Add(fp); fp.SetPosition(P(x, y))

# ---------- расстановка ----------
missing = []
for ref, pl in cfg["place"].items():
    fp = fps.get(ref)
    if fp is None: missing.append(ref); continue
    x, y, rot = pl[0], pl[1], pl[2] if len(pl) > 2 else 0
    side = pl[3] if len(pl) > 3 else "F"
    if side == "B" and not fp.IsFlipped():
        try:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        except Exception:
            try: fp.Flip(fp.GetPosition(), False)
            except Exception: fp.Flip(fp.GetPosition())
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(P(x, y))
unplaced = [r for r in fps if r not in cfg["place"] and not r.startswith("H") and r != cfg.get("nfc_antenna", {}).get("ref")]
print("missing in board:", missing, "| not in cfg:", unplaced)

# выравнивание модуля по краю (антенна ESP32 к верхнему краю)
if "align_top" in cfg:
    ref = cfg["align_top"]; fp = fps[ref]
    bb = None
    for it in fp.GraphicalItems():
        if it.GetLayer() == pcbnew.F_Fab and it.GetClass() in ("PCB_SHAPE", "FP_SHAPE"):
            b = it.GetBoundingBox()
            if bb is None: bb = b
            else: bb.Merge(b)
    top = pcbnew.ToMM(bb.GetTop()) - OY
    dy = -top + cfg.get("align_top_offset", 0.0)
    p = fp.GetPosition(); fp.SetPosition(V(p.x, p.y + MM(dy)))
    print("align_top", ref, "shift", round(dy, 3), "fab bbox", [round(pcbnew.ToMM(v) - o, 2) for v, o in
          ((bb.GetLeft(), OX), (bb.GetTop() + MM(dy), OY), (bb.GetRight(), OX), (bb.GetBottom() + MM(dy), OY))])

# назначить сети падам антенны
if "nfc_antenna" in cfg:
    a = cfg["nfc_antenna"]; fp = fps[a["ref"]]
    nets = board.GetNetsByName()
    for pd in fp.Pads():
        nn = a["nets"][pd.GetNumber()]
        pd.SetNet(board.FindNet(nn))
    st, en, ww = a["_underpass"]
    t = pcbnew.PCB_TRACK(board); t.SetStart(P(*st)); t.SetEnd(P(*en)); t.SetWidth(MM(ww))
    t.SetLayer(pcbnew.B_Cu); t.SetNet(board.FindNet(a["nets"]["2"])); t.SetLocked(True); board.Add(t)

# ---------- короткие перемычки между падами одного футпринта ----------
for st_ in cfg.get("stubs", []):
    ref, pa, pb, wd = st_[:4]
    way = st_[4] if len(st_) > 4 else []
    fp = fps[ref]
    A = [p for p in fp.Pads() if p.GetNumber() == pa][0]
    if pb.startswith("@"):
        dx, dy = [float(v) for v in pb[1:].split(",")]
        endp = V(fp.GetPosition().x + MM(dx), fp.GetPosition().y + MM(dy)); net = A.GetNet()
    else:
        B = [p for p in fp.Pads() if p.GetNumber() == pb][0]
        assert A.GetNetCode() == B.GetNetCode(), (ref, pa, pb)
        endp = B.GetPosition(); net = A.GetNet()
    pts = [A.GetPosition()] + [P(*w_) for w_ in way] + [endp]
    for i in range(len(pts) - 1):
        t = pcbnew.PCB_TRACK(board); t.SetStart(pts[i]); t.SetEnd(pts[i + 1]); t.SetWidth(MM(wd))
        t.SetLayer(pcbnew.F_Cu); t.SetNet(net); board.Add(t)

for vv in cfg.get("vias", []):
    ref, pa, x, y = vv[:4]; way = vv[4] if len(vv) > 4 else []
    fp = fps[ref]; A = [p for p in fp.Pads() if p.GetNumber() == pa][0]
    pts = [A.GetPosition()] + [P(*w_) for w_ in way] + [P(x, y)]
    for i in range(len(pts) - 1):
        t = pcbnew.PCB_TRACK(board); t.SetStart(pts[i]); t.SetEnd(pts[i + 1]); t.SetWidth(MM(0.25))
        t.SetLayer(pcbnew.F_Cu); t.SetNet(A.GetNet()); board.Add(t)
    v = pcbnew.PCB_VIA(board); v.SetPosition(P(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(A.GetNet()); board.Add(v)

# ---------- зоны ----------
def outline_poly(zone, poly):
    ol = zone.Outline(); ol.NewOutline()
    for (x, y) in poly: ol.Append(MM(OX + x), MM(OY + y))

LAYERS = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu}
inset = cfg.get("zone_inset", 0.3)
full = [(inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset)]
for zc in cfg.get("zones", []):
    z = pcbnew.ZONE(board)
    z.SetLayer(LAYERS[zc["layer"]])
    z.SetNet(board.FindNet(zc["net"]))
    outline_poly(z, zc.get("poly", full))
    z.SetMinThickness(MM(0.2))
    z.SetLocalClearance(MM(zc.get("clearance", 0.25)))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetAssignedPriority(zc.get("priority", 0))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)

for kc in cfg.get("keepouts", []):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetLayerSet(pcbnew.LSET.AllCuMask() if hasattr(pcbnew.LSET, "AllCuMask") else pcbnew.LSET_AllCuMask())
    outline_poly(z, kc["poly"])
    z.SetDoNotAllowZoneFills(True) if hasattr(z, "SetDoNotAllowZoneFills") else z.SetDoNotAllowCopperPour(True)
    z.SetDoNotAllowTracks(kc.get("tracks", True))
    z.SetDoNotAllowVias(kc.get("vias", True))
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(kc.get("name", "keepout"))
    board.Add(z)

# ---------- надписи ----------
for tx in cfg.get("texts", []):
    t = pcbnew.PCB_TEXT(board); t.SetText(tx["text"]); t.SetPosition(P(tx["x"], tx["y"]))
    t.SetLayer(pcbnew.F_SilkS if tx.get("layer", "F") == "F" else pcbnew.B_SilkS)
    t.SetTextSize(V(MM(tx.get("size", 1.0)), MM(tx.get("size", 1.0)))); t.SetTextThickness(MM(0.15))
    if tx.get("layer", "F") == "B": t.SetMirrored(True)
    board.Add(t)

pcbnew.SaveBoard(sys.argv[3], board)
print("saved", sys.argv[3])
