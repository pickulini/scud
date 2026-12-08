# add_cc1101.py <in_base.kicad_pcb> <out_base.kicad_pcb>
# Плата HF rev3c: добавляет блок Sub-GHz CC1101 (типовая схема TI SWRS061, рис. 10, номиналы 433 МГц),
# два ВЧ-ключа PE4259 (ветви LOW 315/433 и HIGH 868/915), инвертор для второго ключа, разъём u.FL,
# и заменяет шлейф J1 1x8 на 1x10 (добавлены CC_CS, CC_GDO0).
import sys, os, pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V
FPROOT = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
b = pcbnew.LoadBoard(sys.argv[1]); OUT = sys.argv[2]
C04 = "Capacitor_SMD:C_0402_1005Metric"; L04 = "Inductor_SMD:L_0402_1005Metric"; R04 = "Resistor_SMD:R_0402_1005Metric"
parts = {
 # ---- CC1101
 "U2":  ("Package_DFN_QFN:Texas_RGP0020H_VQFN-20-1EP_4x4mm_P0.5mm_EP2.4x2.4mm", "CC1101",
         {"1":"SPI_SCK","2":"SPI_MISO","3":"RF_BAND","4":"P3V3","5":"CC_DCPL","6":"CC_GDO0","7":"CC_CS",
          "8":"CC_XQ1","9":"P3V3","10":"CC_XQ2","11":"P3V3","12":"CC_RFP","13":"CC_RFN","14":"P3V3","15":"P3V3",
          "16":"GND","17":"CC_RBIAS","18":"P3V3","19":"GND","20":"SPI_MOSI","21":"GND"}),
 "Y2":  ("Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "26MHz", {"1":"CC_XQ1","2":"GND","3":"CC_XQ2","4":"GND"}),
 "C81": (C04, "27pF", {"1":"CC_XQ1","2":"GND"}),
 "C101":(C04, "27pF", {"1":"CC_XQ2","2":"GND"}),
 "R171":(R04, "56k 1%", {"1":"CC_RBIAS","2":"GND"}),
 "C51": (C04, "100nF", {"1":"CC_DCPL","2":"GND"}),
 "C41": (C04, "100nF", {"1":"P3V3","2":"GND"}),   # DVDD (4)
 "C42": (C04, "100nF", {"1":"P3V3","2":"GND"}),   # AVDD (9)
 "C43": (C04, "100nF", {"1":"P3V3","2":"GND"}),   # AVDD (11)
 "C44": (C04, "100nF", {"1":"P3V3","2":"GND"}),   # AVDD (14/15)
 "C45": ("Capacitor_SMD:C_0603_1608Metric", "4.7uF", {"1":"P3V3","2":"GND"}),
 # ---- балун 433 МГц (TI: C121/C131 3.9pF, L121/L131 27nH, C124 220pF)
 "C131":(C04, "3.9pF", {"1":"CC_RFN","2":"GND"}),
 "L131":(L04, "27nH", {"1":"CC_RFN","2":"RF_BX"}),
 "C121":(C04, "3.9pF", {"1":"CC_RFP","2":"RF_BX"}),
 "L121":(L04, "27nH", {"1":"CC_RFP","2":"RF_LB"}),
 "C124":(C04, "220pF", {"1":"RF_LB","2":"GND"}),
 "C127":(C04, "100pF", {"1":"RF_BX","2":"RF_SWIN"}),      # разделительный перед ключом
 # ---- ключ 1 (вход), PE4259: 1 RF1, 2 GND, 3 RF2, 4 CTRL, 5 RFC, 6 VDD
 "SW1": ("Package_TO_SOT_SMD:SOT-363_SC-70-6", "PE4259", {"1":"RF_LOW_A","2":"GND","3":"RF_HIGH_A","4":"RF_BAND","5":"RF_SWIN","6":"P3V3"}),
 # ---- ветвь LOW 315/433 (TI 433: L122 22nH, C122 8.2pF, L123 27nH, C123 5.6pF)
 "L122":(L04, "22nH", {"1":"RF_LOW_A","2":"RF_LF1"}),
 "C122":(C04, "8.2pF", {"1":"RF_LF1","2":"GND"}),
 "L123":(L04, "27nH", {"1":"RF_LF1","2":"RF_LOW_B"}),
 "C123":(C04, "5.6pF", {"1":"RF_LOW_B","2":"GND"}),
 # ---- ветвь HIGH 868/915 (TI 868: L123 12nH, C123 3.3pF, L124 12nH) + место под подстройку
 "C130":(C04, "DNP", {"1":"RF_HIGH_A","2":"GND"}),
 "L133":(L04, "12nH", {"1":"RF_HIGH_A","2":"RF_HF1"}),
 "C133":(C04, "3.3pF", {"1":"RF_HF1","2":"GND"}),
 "L134":(L04, "12nH", {"1":"RF_HF1","2":"RF_HIGH_B"}),
 # ---- ключ 2 (выход): RF1 = HIGH, RF2 = LOW, управление инверсное
 "SW2": ("Package_TO_SOT_SMD:SOT-363_SC-70-6", "PE4259", {"1":"RF_HIGH_B","2":"GND","3":"RF_LOW_B","4":"RF_BAND_N","5":"RF_ANTC","6":"P3V3"}),
 "U3":  ("Package_TO_SOT_SMD:SOT-353_SC-70-5", "74LVC1G04", {"1":"","2":"RF_BAND","3":"GND","4":"RF_BAND_N","5":"P3V3"}),
 "C125":(C04, "220pF", {"1":"RF_ANTC","2":"RF_ANT"}),
 "J3":  ("Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", "U.FL", {"1":"RF_ANT","2":"GND"}),
}
nets = {}
def net(n):
    if not n: return None
    ni = b.FindNet(n)
    if ni is None:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni)
    return ni
def load(fpid):
    lib, name = fpid.split(":", 1)
    return pcbnew.FootprintLoad(os.path.join(FPROOT, lib + ".pretty"), name)
# заменить J1 на 1x10
old = b.FindFootprintByReference("J1"); jn = {p.GetNumber(): p.GetNetname() for p in old.Pads()}
b.Remove(old)
jn.update({"9": "CC_CS", "10": "CC_GDO0"})
parts["J1"] = ("Connector_PinHeader_1.27mm:PinHeader_1x10_P1.27mm_Vertical", "HDR_1x10", jn)
miss = []
for ref, (fpid, val, pn) in parts.items():
    fp = load(fpid); b.Add(fp); fp.SetReference(ref); fp.SetValue(val)
    fp.SetPosition(V(MM(100), MM(100)))
    for p in fp.Pads():
        n = pn.get(p.GetNumber())
        if n is None:
            if p.GetNumber(): miss.append(ref + "." + p.GetNumber())
            continue
        nn = net(n)
        if nn is not None: p.SetNet(nn)
pcbnew.SaveBoard(OUT, b); print("added", len(parts), "parts; unassigned pads:", miss)
