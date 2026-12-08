# hf3d_edit.py <in hf3c_final.kicad_pcb> <out hf3d_place.kicad_pcb>
# Плата HF rev3d:
#  - ST25R3916 подключён по даташиту: VDD_D/VDD_A/VDD_RF/VDD_AM — отдельные цепи с конденсаторами, AGDC — конденсаторы,
#    BSS (29) = RF_CS, CSI (25) свободен, I2C_EN (20) на землю, VDD_DR (14) = VDD_RF;
#  - согласование антенны по схеме ST: L (EMC) -> C0 на землю -> Cser -> (Cpar + подстроечный) -> Rдемпф -> антенна,
#    приём через делитель 8,2 пФ / 150 пФ;
#  - шлейф J1: контакт 8 (бывш. RF_EN) = GND;
#  - CC1101: 4 дополнительных переходных в земляной площадке.
import sys, os, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
FPROOT = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
b = pcbnew.LoadBoard(sys.argv[1]); OUT = sys.argv[2]
C04 = "Capacitor_SMD:C_0402_1005Metric"; R04 = "Resistor_SMD:R_0402_1005Metric"; L06 = "Inductor_SMD:L_0603_1608Metric"
def P(x, y): return V(MM(100 + x), MM(100 + y))
def net(n):
    if not n: return None
    ni = b.FindNet(n)
    if ni is None:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni)
    return ni
def load(fpid):
    lib, name = fpid.split(":", 1)
    return pcbnew.FootprintLoad(os.path.join(FPROOT, lib + ".pretty"), name)

# ---------- 1. новые и заменяемые компоненты: ref -> (fp, value, x, y, rot, {pad: net})
NEW = {
 "L1":  (L06, "270nH 0.4A", 20.25, 40.1, 90, {"1": "TXO1", "2": "EMC1"}),
 "L2":  (L06, "270nH 0.4A", 18.5, 40.1, 90, {"1": "TXO2", "2": "EMC2"}),
 "C16": (C04, "56pF C0G", 21.95, 39.3, 0,   {"1": "EMC1", "2": "MA1"}),
 "C17": (C04, "56pF C0G", 16.8, 39.3, 180, {"1": "EMC2", "2": "MA2"}),
 "C18": (C04, "150pF C0G", 23.45, 39.8, 90, {"1": "GND", "2": "MA1"}),
 "C19": (C04, "150pF C0G", 15.3, 39.8, 90, {"1": "GND", "2": "MA2"}),
 "C20": (C04, "33pF C0G (tune)", 24.45, 39.8, 90, {"1": "GND", "2": "MA1"}),
 "C21": (C04, "33pF C0G (tune)", 14.3, 39.8, 90, {"1": "GND", "2": "MA2"}),
 "R1":  (R04, "1.5R", 23.45, 38.0, 180, {"1": "MA1", "2": "ANT_A"}),
 "R2":  (R04, "1.5R", 15.3, 38.0, 0,   {"1": "MA2", "2": "ANT_B"}),
 "C22": (C04, "150pF C0G", 15.9, 45.6, 180, {"1": "RXI1", "2": "GND"}),
 "C23": (C04, "150pF C0G", 15.9, 46.7, 180, {"1": "RXI2", "2": "GND"}),
 "C24": (C04, "10nF", 24.6, 41.78, 90, {"1": "VDD_RF", "2": "GND"}),
 "C26": (C04, "2.2uF", 25.6, 41.78, 90, {"1": "VDD_AM", "2": "GND"}),
 "C27": (C04, "1nF", 26.6, 41.78, 90, {"1": "VDD_AM", "2": "GND"}),
 "C28": (C04, "1uF", 15.9, 48.9, 180, {"1": "AGDC", "2": "GND"}),
 "C29": (C04, "10nF", 15.9, 47.8, 180, {"1": "AGDC", "2": "GND"}),
}
# существующие: ref -> (value, x, y, rot, {pad: net})
MOD = {
 "C2":  ("100nF", 24.2, 43.2, 0,   {"1": "P3V3", "2": "GND"}),      # VDD (8)
 "C3":  ("10nF",  26.1, 43.2, 180, {"1": "P3V3", "2": "GND"}),      # VDD_TX (10)
 "C4":  ("100nF", 24.2, 47.7, 0,   {"1": "P3V3", "2": "GND"}),      # VDD_IO (1)
 "C5":  ("2.2uF", 26.1, 46.6, 180, {"1": "VDD_D", "2": "GND"}),
 "C6":  ("10nF",  24.2, 46.6, 0,   {"1": "VDD_D", "2": "GND"}),
 "C7":  ("2.2uF", 26.1, 44.3, 180, {"1": "VDD_A", "2": "GND"}),
 "C8":  ("10nF",  24.2, 44.3, 0,   {"1": "VDD_A", "2": "GND"}),
 "C9":  ("2.2uF", 23.6, 41.78, 90, {"1": "VDD_RF", "2": "GND"}),
 "C12": ("220pF C0G", 21.95, 40.4, 0,   {"1": "EMC1", "2": "GND"}),
 "C13": ("220pF C0G", 16.8, 40.4, 180, {"1": "EMC2", "2": "GND"}),
 "C14": ("8.2pF C0G", 25.45, 39.8, 90, {"1": "RXI2", "2": "MA1"}),
 "C15": ("8.2pF C0G", 13.3, 39.8, 90, {"1": "RXI1", "2": "MA2"}),
}
MOVE = {"Y1": (29.0, 44.6), "C10": (29.0, 41.2), "C11": (32.0, 44.6)}
U1NETS = {"1": "P3V3", "2": "", "3": "VDD_D", "7": "VDD_A", "8": "P3V3", "9": "VDD_RF", "10": "P3V3", "11": "VDD_AM",
          "14": "VDD_RF", "20": "GND", "24": "AGDC", "25": "", "29": "RF_CS"}

# сначала добавление посадочных мест
old_l = [b.FindFootprintByReference(ref) for ref in ("L1", "L2")]
for ref, (fpid, val, x, y, rot, pn) in NEW.items():
    fp = load(fpid); b.Add(fp); fp.SetReference(ref); fp.SetValue(val)
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    for p in fp.Pads(): p.SetNet(net(pn[p.GetNumber()]))
for ref, (val, x, y, rot, pn) in MOD.items():
    fp = b.FindFootprintByReference(ref); fp.SetValue(val); fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    for p in fp.Pads(): p.SetNet(net(pn[p.GetNumber()]))
for ref, (x, y) in MOVE.items(): b.FindFootprintByReference(ref).SetPosition(P(x, y))
u1 = b.FindFootprintByReference("U1")
for p in u1.Pads():
    n = U1NETS.get(p.GetNumber())
    if n is None: continue
    if n == "": p.SetNetCode(0)
    else: p.SetNet(net(n))
for p in b.FindFootprintByReference("J1").Pads():
    if p.GetNumber() == "8": p.SetNet(net("GND"))

for o in old_l: b.Remove(o)
# ---------- 2. снять старые дорожки
RIPNETS = {"SPI_SCK", "SPI_MOSI", "SPI_MISO", "RF_CS", "RF_IRQ", "RF_EN", "XTAL1", "XTAL2", "TXO1", "TXO2", "ANT_A", "ANT_B",
           "RXI1", "RXI2", "CSO"}
WIN = (3.0, 36.0, 37.0, 51.6)
def inw(p): return WIN[0] <= ToMM(p.x) - 100 <= WIN[2] and WIN[1] <= ToMM(p.y) - 100 <= WIN[3]
def in_ep(p): return abs(ToMM(p.x) - 120.0) < 1.6 and abs(ToMM(p.y) - 145.5) < 1.6
rm = []
for t in list(b.GetTracks()):
    if t.GetNetname() in ("RF_EN", "CSO"): rm.append(t); continue
    if t.IsLocked() and not ((inw(t.GetStart()) or inw(t.GetEnd())) and t.GetNetname() not in ("GND",)): continue
    if t.GetClass() == "PCB_VIA":
        if t.GetNetname() == "GND" and in_ep(t.GetPosition()): continue
        if t.GetNetname() in RIPNETS or inw(t.GetPosition()): rm.append(t)
    else:
        if t.GetNetname() in RIPNETS or inw(t.GetStart()) or inw(t.GetEnd()): rm.append(t)
for t in rm: b.Remove(t)

# ---------- 3. ручная разводка (заблокирована)
def pad(ref, num):
    fps = [f for f in b.GetFootprints() if f.GetReference() == ref]
    for p in fps[-1].Pads():
        if p.GetNumber() == num: return (ToMM(p.GetPosition().x) - 100, ToMM(p.GetPosition().y) - 100)
    raise KeyError((ref, num))
def path(netname, pts, w, layer=pcbnew.F_Cu):
    n = b.FindNet(netname); assert n is not None, netname
    for a, c in zip(pts, pts[1:]):
        if abs(a[0] - c[0]) < 1e-6 and abs(a[1] - c[1]) < 1e-6: continue
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(MM(w)); t.SetLayer(layer)
        t.SetNet(n); t.SetLocked(True); b.Add(t)
def via(netname, x, y):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
    v.SetNet(b.FindNet(netname)); v.SetLocked(True); b.Add(v)
W = 0.5
# передатчик: выводы 13 (TXO1), 15 (TXO2) -> дроссели
p13 = pad("U1", "13"); p15 = pad("U1", "15"); p14 = pad("U1", "14")
l1 = pad("L1", "1"); l2 = pad("L2", "1")
path("TXO1", [p13, (p13[0], 42.5), (l1[0], 42.5 - (l1[0] - p13[0])), l1], 0.3)
path("TXO2", [p15, (p15[0], 42.5), (l2[0], 42.5 - (p15[0] - l2[0])), l2], 0.3)
# VDD_DR (14) -> переходное (дальше автотрассировка до VDD_RF)
path("VDD_RF", [p14, (p14[0], 42.0)], 0.2); via("VDD_RF", p14[0], 42.0)
# EMC
a = pad("L1", "2"); c = pad("C16", "1"); d = pad("C12", "1")
path("EMC1", [a, (c[0], a[1]), c], W); path("EMC1", [c, d], W)
a = pad("L2", "2"); c = pad("C17", "1"); d = pad("C13", "1")
path("EMC2", [a, (c[0], a[1]), c], W); path("EMC2", [c, d], W)
# узел согласования и демпфирующий резистор
m = [pad("C16", "2"), pad("C18", "2"), pad("C20", "2"), pad("C14", "2")]
path("MA1", m, W); r = pad("R1", "1"); path("MA1", [(r[0], m[1][1]), r], W)
m = [pad("C17", "2"), pad("C19", "2"), pad("C21", "2"), pad("C15", "2")]
path("MA2", m, W); r = pad("R2", "1"); path("MA2", [(r[0], m[1][1]), r], W)
# к антенне
r = pad("R1", "2"); an = pad("ANT1", "2")
path("ANT_A", [r, (an[0], r[1] - (r[0] - an[0])), an], W)
r = pad("R2", "2"); an = pad("ANT1", "1")
path("ANT_B", [r, (r[0] + (r[1] - an[1]), an[1]), an], W)
# земляные выводы микросхемы -> центральная площадка; I2C_EN (20) на землю рядом с 21
q = pad("U1", "12"); path("GND", [q, (q[0], q[1] + 1.2)], 0.25)
q = pad("U1", "16"); path("GND", [q, (q[0], 42.7), (q[0] - 0.5, 42.2), (17.4, 42.2)], 0.2); via("GND", 17.4, 42.2)
for num in ("26",):
    q = pad("U1", num); path("GND", [q, (q[0], q[1] - 1.2)], 0.25)
for num in ("6",):
    q = pad("U1", num); path("GND", [q, (q[0] - 1.2, q[1])], 0.25)
for num in ("20", "21"):
    q = pad("U1", num); path("GND", [q, (q[0] + 1.2, q[1])], 0.25)
# CC1101: дополнительные переходные в земляной площадке
for dx, dy in ((-0.75, 0.2), (0.75, 0.2), (-0.75, 0.9), (0.75, 0.9)):
    via("GND", 10.0 + dx, 56.5 + dy)
for t in b.GetDrawings():
    if t.GetClass() == "PCB_TEXT" and "SCUD HF" in t.GetText(): t.SetText("SCUD HF v3.2")
pcbnew.SaveBoard(OUT, b)
print("hf3d: new", len(NEW), "moved", len(MOD), "ripped", len(rm))
