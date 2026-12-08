import pcbnew, sys
n = sys.argv[1]
b = pcbnew.LoadBoard(n + ".kicad_pcb")
ok = pcbnew.ImportSpecctraSES(b, n + ".ses")
print("import", ok, "tracks", len(b.GetTracks()))
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard(n + "_routed.kicad_pcb", b)
import shutil; shutil.copy(n + ".kicad_pro", n + "_routed.kicad_pro")
