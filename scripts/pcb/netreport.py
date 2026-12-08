import pcbnew, sys, collections
b = pcbnew.LoadBoard(sys.argv[1])
nets = collections.defaultdict(list)
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = p.GetNetname()
        if n: nets[n].append(fp.GetReference()+"."+p.GetName())
for n in sorted(nets):
    v = sorted(set(nets[n]))
    print("%-12s (%2d) %s" % (n, len(v), " ".join(v)))
