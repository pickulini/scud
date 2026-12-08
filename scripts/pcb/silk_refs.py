# silk_refs.py <in> <out>: позиционные обозначения — на слой Fab (плата плотная, на шелкографии они налезают на пады);
# на шелкографии остаются контуры, ключи, подписи разъёмов и текст платы
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); n = 0
for fp in b.GetFootprints():
    r = fp.Reference()
    if r.GetLayer() == pcbnew.F_SilkS: r.SetLayer(pcbnew.F_Fab); n += 1
    elif r.GetLayer() == pcbnew.B_SilkS: r.SetLayer(pcbnew.B_Fab); n += 1
    v = fp.Value(); v.SetVisible(False)
pcbnew.SaveBoard(sys.argv[2], b); print("refs moved", n)
