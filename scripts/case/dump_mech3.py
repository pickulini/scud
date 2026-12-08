# dump_mech3.py: посадочные места трёх плат rev3c (координаты от левого верхнего угла платы) -> mech3.json
import sys, pcbnew, json, os
H = os.path.expanduser("~/scud_pcb/rev3/")
out = {}
for name, path in [("core", "core3c_final.kicad_pcb"), ("hf", "hf3c_final.kicad_pcb"), ("lf", "lf3_final.kicad_pcb")]:
    b = pcbnew.LoadBoard(H + path)
    bb = b.GetBoardEdgesBoundingBox(); ox, oy = bb.GetLeft(), bb.GetTop()
    mm = lambda v: round(pcbnew.ToMM(v), 2)
    fps = []
    for f in b.GetFootprints():
        fb = f.GetBoundingBox(False, False)
        pads = [[p.GetNumber(), mm(p.GetPosition().x - ox), mm(p.GetPosition().y - oy), mm(p.GetSize().x), mm(p.GetSize().y), p.HasHole()] for p in f.Pads()]
        fps.append(dict(ref=f.GetReference(), val=f.GetValue(), fp=str(f.GetFPID().GetLibItemName()),
                        side="B" if f.GetLayer() == pcbnew.B_Cu else "F", pos=[mm(f.GetPosition().x - ox), mm(f.GetPosition().y - oy)],
                        rot=f.GetOrientationDegrees(), box=[mm(fb.GetLeft() - ox), mm(fb.GetTop() - oy), mm(fb.GetRight() - ox), mm(fb.GetBottom() - oy)],
                        tht=any(p.HasHole() for p in f.Pads()), pads=pads))
    out[name] = dict(size=[mm(bb.GetWidth()), mm(bb.GetHeight())], fps=fps)
json.dump(out, open(H + "mech3.json", "w"), indent=1)
for n, d in out.items(): print(n, d["size"], len(d["fps"]))
