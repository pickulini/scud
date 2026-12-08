# import_ses4.py NAME: импорт SES Freerouting с восстановлением пропавших элементов.
# Freerouting 2.1 не пишет в SES цепи, которые он не трогал (вместе с их фиксированными и уже готовыми
# дорожками). Поэтому после импорта: 1) недостающие заблокированные элементы копируются из исходной платы;
# 2) цепи, которых нет в SES, восстанавливаются из исходной платы целиком.
import sys, re, shutil, pcbnew
n = sys.argv[1]
src = pcbnew.LoadBoard(n + ".kicad_pcb")
b = pcbnew.LoadBoard(n + ".kicad_pcb")
ses_nets = set(m.strip('"') for m in re.findall(r'\(net ("[^"]+"|\S+)', open(n + ".ses").read()))
ok = pcbnew.ImportSpecctraSES(b, n + ".ses")
def key(t):
    if t.GetClass() == "PCB_VIA": return ("V", t.GetNetname(), t.GetPosition().x // 1000, t.GetPosition().y // 1000)
    a, c = sorted([(t.GetStart().x // 1000, t.GetStart().y // 1000), (t.GetEnd().x // 1000, t.GetEnd().y // 1000)])
    return ("T", t.GetNetname(), t.GetLayer(), a, c)
have = set(key(t) for t in b.GetTracks())
add = 0; addn = 0
for t in src.GetTracks():
    k = key(t)
    if k in have: continue
    if t.IsLocked() or t.GetNetname() not in ses_nets:
        c = t.Duplicate(); c.SetNet(b.FindNet(t.GetNetname())); b.Add(c); have.add(k)
        if t.IsLocked(): add += 1
        else: addn += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(n + "_routed.kicad_pcb", b)
shutil.copy(n + ".kicad_pro", n + "_routed.kicad_pro")
print("import", ok, "tracks", len(b.GetTracks()), "restored locked", add, "restored untouched-net items", addn)
