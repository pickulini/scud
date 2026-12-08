# p3v3_zone.py <in> <out>: полигоны P3V3 на In2.Cu (сигнальный слой) там, где он почти свободен:
# нижняя часть платы (силовая зона, гнездо Flipper, шлейф HF) и правая полоса у J3.
# Заливка обтекает дорожки In2; островки без связи с P3V3 удаляются.
import sys, pcbnew
from pcbnew import FromMM as MM
b = pcbnew.LoadBoard(sys.argv[1]); OX = OY = 100.0
net = b.FindNet("P3V3")
def zone(pts):
    z = pcbnew.ZONE(b); z.SetLayer(pcbnew.In2_Cu); z.SetNet(net)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts: ol.Append(MM(OX + x), MM(OY + y))
    z.SetMinThickness(MM(0.25)); z.SetLocalClearance(MM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4)); z.SetAssignedPriority(0)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
zone([(0.4, 37.0), (43.6, 37.0), (43.6, 57.6), (0.4, 57.6)])
zone([(37.0, 16.0), (43.6, 16.0), (43.6, 36.9), (37.0, 36.9)])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b); print("p3v3 zones added")
