# move_prot.py <in> <out>: перестановка защиты гнезда Flipper под порядок выводов J4 (rev3c, вариант 2)
# + снятие незаблокированной разводки в перегруженных местах для повторного прохода Freerouting.
import sys, pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I as V
b = pcbnew.LoadBoard(sys.argv[1]); O = 100.0
P = lambda x, y: V(MM(O + x), MM(O + y))
G = {"RN1": ([("FP_SWC","J_SWC"),("SPI_MOSI","J_MOSI"),("SPI_MISO","J_MISO"),("FP_SIO","J_SIO")], 38.6),
     "RN2": ([("FP_PA4","J_PA4"),("FP_UART_TX","J_TX"),("SPI_SCK","J_SCK"),("FP_UART_RX","J_RX")], 32.6),
     "RN3": ([("FP_PB2","J_PB2"),("I2C_SDA","J_SDA"),("FP_PC3","J_PC3"),("I2C_SCL","J_SCL")], 26.6)}
Y = 55.0
prot_nets = set()
for k, (ref, (grp, x)) in enumerate(G.items()):
    rn = b.FindFootprintByReference(ref); esd = b.FindFootprintByReference("U%d" % (9 + k))
    rn.SetPosition(P(x, Y)); esd.SetPosition(P(x + 2.4, Y))
    m = {}; e = {"3": "GND", "8": "GND"}
    for i, (a, j) in enumerate(grp):
        m[str(i + 1)] = a; m[str(8 - i)] = j; prot_nets.update((a, j))
    for pin, flow, (a, j) in zip(("1", "2", "4", "5"), ("10", "9", "7", "6"), grp): e[pin] = j; e[flow] = j
    for p in rn.Pads(): p.SetNet(b.FindNet(m[p.GetNumber()]))
    for p in esd.Pads(): p.SetNet(b.FindNet(e[p.GetNumber()]))
b.FindFootprintByReference("R50").SetPosition(P(23.6, Y))
b.FindFootprintByReference("D6").SetPosition(P(24.9, Y))
b.FindFootprintByReference("C70").SetPosition(P(21.7, Y + 0.4))
b.FindFootprintByReference("C71").SetPosition(P(43.1, 53.0))
prot_nets.update(("OWIRE", "J_OWIRE"))
BOX = [(28.5, 50.0, 34.5, 57.5), (2.5, 51.0, 12.5, 62.5), (19.5, 54.0, 26.5, 58.5)]
def inbox(x, y): return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in BOX)
for z in [z for z in b.Zones() if z.GetNetname() == "P3V3"]: b.Remove(z)
rm = 0
for t in list(b.GetTracks()):
    if t.IsLocked(): continue
    pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
    xy = [(ToMM(p.x) - O, ToMM(p.y) - O) for p in pts]
    if (t.GetNetname() in prot_nets and any(y > 47.0 for _, y in xy)) or any(inbox(x, y) for x, y in xy):
        b.Remove(t); rm += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("moved; removed", rm)
