# core_zones4.py (44x70) <in> <out>: In1 = сплошная GND, In2 = сигнальный, F/B = заливка GND
import sys, pcbnew
from pcbnew import FromMM as MM
b = pcbnew.LoadBoard(sys.argv[1])
b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER); b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_SIGNAL)
W, L, OX, OY, ins = 44.0, 70.0, 100.0, 100.0, 0.3
gnd = b.FindNet("GND")
for layer, prio in ((pcbnew.In1_Cu, 1), (pcbnew.F_Cu, 0), (pcbnew.B_Cu, 0)):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((ins, ins), (W - ins, ins), (W - ins, L - ins), (ins, L - ins)): ol.Append(MM(OX + x), MM(OY + y))
    z.SetMinThickness(MM(0.2)); z.SetLocalClearance(MM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.35)); z.SetAssignedPriority(prio)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("zones ok")
