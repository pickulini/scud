import pcbnew, sys
for n in sys.argv[1:]:
    b = pcbnew.LoadBoard(n + ".kicad_pcb")
    ok = pcbnew.ExportSpecctraDSN(b, n + ".dsn")
    print(n, "dsn", ok)
