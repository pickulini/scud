# renet_fpcc.py <in> <out>: прямой режим «внешний CC1101» для Flipper (rev3c):
#   Flipper PA4 (CS) -> CC_CS, Flipper PB2 (GDO0) -> CC_GDO0 (через те же 100 Ом и TVS);
#   RP2040 GPIO18 (вывод 29) освобождается; ESP IO48 (площадка 25) -> TE экрана (J1.7, сеть LCD_TE).
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
te = pcbnew.NETINFO_ITEM(b, "LCD_TE"); b.Add(te)
N = {n: b.FindNet(n) for n in ("CC_CS", "CC_GDO0", "LCD_TE")}
def setpad(ref, num, net):
    fp = b.FindFootprintByReference(ref)
    for p in fp.Pads():
        if p.GetNumber() == num:
            old = p.GetNetname(); p.SetNet(N[net] if net else b.FindNet("")) if net else p.SetNetCode(0); return old
for ref in ("RN2", "RN3"):
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNetname() == "FP_PA4": p.SetNet(N["CC_CS"]); print(ref, p.GetNumber(), "-> CC_CS")
        if p.GetNetname() == "FP_PB2": p.SetNet(N["CC_GDO0"]); print(ref, p.GetNumber(), "-> CC_GDO0")
for p in b.FindFootprintByReference("U6").Pads():
    if p.GetNumber() == "29": p.SetNetCode(0)
esp25 = [p for p in b.FindFootprintByReference("U1").Pads() if p.GetNumber() == "25"][0]
ex, ey = esp25.GetPosition().x, esp25.GetPosition().y
esp25.SetNet(N["LCD_TE"])
for p in b.FindFootprintByReference("J1").Pads():
    if p.GetNumber() == "7": p.SetNet(N["LCD_TE"])
# дорожки: FP_PA4 — удалить все; FP_PB2 — удалить все, кроме «собачьей кости» у площадки 25 (она станет LCD_TE)
keep, rm = [], []
for t in b.GetTracks():
    n = t.GetNetname()
    if n not in ("FP_PA4", "FP_PB2"): continue
    if n == "FP_PB2" and t.IsLocked():
        pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
        if any(abs(p.x - ex) < pcbnew.FromMM(0.05) and abs(p.y - ey) < pcbnew.FromMM(2.5) for p in pts):
            keep.append(t); continue
    rm.append(t)
for t in keep: t.SetNet(N["LCD_TE"])
for t in rm: b.Remove(t)
pcbnew.SaveBoard(sys.argv[2], b); print("kept dogbone", len(keep), "removed", len(rm))
