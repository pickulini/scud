# strip_old.py <in> <out> REF,REF — удалить дорожки, зоны, указанные футпринты
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); rm = sys.argv[3].split(",") if len(sys.argv) > 3 else []
fps = [(f.GetReference(), f) for f in b.GetFootprints()]
dels = [f for r, f in fps if r in rm or r.startswith("H")]
tr = list(b.GetTracks()); zs = list(b.Zones()); tx = list(b.GetDrawings())
for t in tr: b.Remove(t)
for z in zs: b.Remove(z)
for d in tx: b.Remove(d)
for f in dels: b.Remove(f)
pcbnew.SaveBoard(sys.argv[2], b); print("ok removed", len(dels))
