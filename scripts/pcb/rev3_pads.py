import pcbnew, os
R="/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
for lib,n in [("Connector_USB","USB_C_Receptacle_HRO_TYPE-C-31-M-12"),("Button_Switch_SMD","SW_SPST_TL3342"),("Button_Switch_SMD","SW_SPDT_PCM12"),("Connector_PinSocket_2.54mm","PinSocket_2x09_P2.54mm_Horizontal"),("Package_DFN_QFN","QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm"),("Package_SON","Winbond_USON-8-1EP_3x2mm_P0.5mm_EP0.2x1.6mm"),("RF_Module","ESP32-S2-MINI-1")]:
    f=pcbnew.FootprintLoad(os.path.join(R,lib+".pretty"),n)
    bb=f.GetBoundingBox(False,False)
    ps=sorted(set((p.GetNumber(),round(pcbnew.ToMM(p.GetPosition().x),2),round(pcbnew.ToMM(p.GetPosition().y),2)) for p in f.Pads()))
    print(n,"bbox",[round(pcbnew.ToMM(v),2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())])
    print("  ",ps[:40] if len(ps)<45 else [p[0] for p in ps])
