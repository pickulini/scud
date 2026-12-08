import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); ref, pin = sys.argv[3], sys.argv[4]
f = b.FindFootprintByReference(ref)
ni = pcbnew.NETINFO_ITEM(b, "NC_%s_%s" % (ref, pin)); b.Add(ni)
for p in f.Pads():
    if p.GetNumber() == pin: p.SetNet(ni)
# убрать висящие куски дорожек этой площадки нет — проверим DRC
pcbnew.SaveBoard(sys.argv[2], b); print("ok")
