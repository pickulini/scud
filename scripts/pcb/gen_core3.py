# -*- coding: utf-8 -*-
# SCUD core rev3 «брусок»: 44x58 мм, 4 слоя, двусторонний монтаж.
# RP2040 (QFN-56) + W25Q16 + 12 МГц вместо RP2040-Zero; голая панель OLED SSD1306 (FPC 30 конт.);
# низкие кнопки TL3342; USB-C, microSD и угловое гнездо Flipper 2x9 — на нижней стороне.
# Запуск (KiCad python): gen_core3.py <out.kicad_pcb>
import sys, os, math
import pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V

FPROOT = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OUT = sys.argv[1]
W, L = 44.0, 58.0
OX, OY = 100.0, 100.0
board = pcbnew.BOARD()

R04 = "Resistor_SMD:R_0402_1005Metric"; C04 = "Capacitor_SMD:C_0402_1005Metric"
C06 = "Capacitor_SMD:C_0603_1608Metric"; C08 = "Capacitor_SMD:C_0805_2012Metric"
LED = "LED_SMD:LED_0603_1608Metric"; L1210 = "Inductor_SMD:L_1210_3225Metric"

comps = {}   # ref -> dict(fp, nets, value, x, y, rot, side)
def add(ref, fp, nets, value, x, y, rot=0, side="F"):
    comps[ref] = dict(fp=fp, nets=nets, value=value, x=x, y=y, rot=rot, side=side)

# =============== питание: USB-C, зарядка, защита, 3V3, 5V ===============
add("J5", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    {"A1":"GND","B1":"GND","A12":"GND","B12":"GND","SH":"GND","A4":"VBUS","B4":"VBUS","A9":"VBUS","B9":"VBUS",
     "A5":"CC1","B5":"CC2","A6":"USB_DP","B6":"USB_DP","A7":"USB_DN","B7":"USB_DN","A8":"","B8":""},
    "USB-C 16P", 9.0, 54.2, "MOUTH_DOWN", "B")
add("R10", R04, {"1":"CC1","2":"GND"}, "5.1k", 19.2, 49.2, 0)
add("R11", R04, {"1":"CC2","2":"GND"}, "5.1k", 19.2, 50.4, 0)
add("U3", "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm",
    {"1":"TEMP","2":"CHG_PROG","3":"GND","4":"VBUS","5":"VBAT","6":"CHG_STBY","7":"CHG_CHRG","8":"VBUS","9":"GND"},
    "TP4056", 16.6, 41.8, 0)
add("R12", R04, {"1":"CHG_PROG","2":"GND"}, "2k", 13.2, 46.4, 90)
add("R13", R04, {"1":"VBUS","2":"TEMP"}, "10k", 14.6, 46.4, 90)
add("R14", R04, {"1":"TEMP","2":"GND"}, "10k", 16.0, 46.4, 90)
add("C10", C04, {"1":"VBUS","2":"GND"}, "1uF", 17.4, 46.4, 90)
add("C11", C06, {"1":"VBAT","2":"GND"}, "10uF", 19.2, 46.6, 90)
add("R15", R04, {"1":"VBUS","2":"CHRG_A"}, "1k", 21.6, 55.6, 0)
add("D3", LED, {"2":"CHRG_A","1":"CHG_CHRG"}, "RED", 21.6, 53.4, 180)
add("R16", R04, {"1":"VBUS","2":"STBY_A"}, "1k", 24.8, 55.6, 0)
add("D4", LED, {"2":"STBY_A","1":"CHG_STBY"}, "GRN", 24.8, 53.4, 180)
add("U4", "Package_TO_SOT_SMD:SOT-23-6", {"1":"G_DIS","2":"GND","3":"G_CHG","4":"","5":"DW_VDD","6":"BM"},
    "DW01A", 23.8, 44.0, 0)
add("Q1", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm",
    {"1":"PMID","8":"PMID","2":"BM","3":"BM","4":"G_DIS","5":"G_CHG","6":"GND","7":"GND"}, "FS8205A", 24.6, 40.4, 0)
add("R17", R04, {"1":"VBAT","2":"DW_VDD"}, "1k", 21.0, 44.4, 90)
add("C12", C04, {"1":"DW_VDD","2":"BM"}, "100nF", 27.2, 43.9, 0)
add("BT1", "CUSTOM:PADS2", {"1":"VBAT","2":"BM"}, "LiPo", 23.2, 37.7, 0)   # SMD-площадки под провода аккумулятора, у защиты
add("SW5", "Button_Switch_SMD:SW_SPDT_PCM12", {"1":"VBAT","2":"VSYS","3":"NC_SW"}, "SW_SLIDE", 3.0, 24.8, "ACT_LEFT")
add("U2", "Package_SON:VSON-14-1EP_3x4.45mm_P0.65mm_EP1.6x4.2mm",
    {"1":"VSYS","10":"VSYS","11":"VSYS","2":"GND","15":"GND","3":"FB33","4":"P3V3","5":"P3V3","6":"SW33B","7":"SW33B",
     "8":"SW33A","9":"SW33A","12":"VSYS","13":"GND","14":"NC_PG"}, "TPS63020", 5.8, 42.8, 0)
add("L1", L1210, {"1":"SW33A","2":"SW33B"}, "1.5uH", 10.3, 42.6, 90)
add("C1", C08, {"1":"VSYS","2":"GND"}, "10uF", 1.9, 43.4, 90)
add("C2", C08, {"1":"P3V3","2":"GND"}, "22uF", 9.6, 46.9, 0)
add("C13", C08, {"1":"P3V3","2":"GND"}, "22uF", 9.6, 49.0, 0)
add("R1", R04, {"1":"P3V3","2":"FB33"}, "560k", 4.0, 39.4, 0)
add("R2", R04, {"1":"FB33","2":"GND"}, "100k", 6.2, 39.4, 0)
add("U5", "Package_TO_SOT_SMD:SOT-563", {"1":"FB5","2":"EN5","3":"VSYS","4":"GND","5":"SW5N","6":"P5V"},
    "TPS61023", 30.2, 41.6, 0)
add("L2", L1210, {"1":"VSYS","2":"SW5N"}, "1uH", 33.8, 41.6, 90)
add("C3", C08, {"1":"VSYS","2":"GND"}, "10uF", 30.0, 44.6, 0)
add("C4", C08, {"1":"P5V","2":"GND"}, "22uF", 37.2, 41.6, 90)
add("C5", C08, {"1":"P5V","2":"GND"}, "22uF", 39.6, 41.6, 90)
add("R3", R04, {"1":"P5V","2":"FB5"}, "750k", 42.4, 40.0, 0)
add("R4", R04, {"1":"FB5","2":"GND"}, "100k", 42.4, 41.6, 0)
add("R5", R04, {"1":"EN5","2":"GND"}, "100k", 42.4, 43.2, 0)

# =============== ESP32-S3-MINI-1 ===============
esp = {"3":"P3V3"}
for p in [1,2,42,43,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65]:
    esp[str(p)] = "GND"
esp.update({
 "8":"BTN1","9":"BTN2","10":"BTN3","11":"BTN4","12":"I2C_SDA","22":"I2C_SCL",
 "13":"RF_IRQ","14":"RF_CS","28":"RF_EN","15":"SPI_MOSI","16":"SPI_SCK","17":"SPI_MISO",
 "39":"SD_CS","40":"SD_MOSI","41":"SD_SCK","44":"SD_MISO","32":"UART_E2R","33":"UART_R2E",
 "5":"FP_UART_TX","6":"FP_UART_RX","7":"FP_PA4","18":"FP_PB2","19":"FP_PC3","25":"EN5",
 "45":"ESP_EN","4":"ESP_IO0","24":"USB_DP","23":"USB_DN",
 # новое в rev3: прошивка/сброс RP2040 со стороны ESP (SWD), сброс OLED
 "34":"RP_SWCLK","35":"RP_SWDIO","36":"RP_RUN","37":"RP_BOOT","38":"OLED_RES",
})
add("U1", "RF_Module:ESP32-S2-MINI-1", esp, "ESP32-S3-MINI-1-N8", 18.0, 10.6, 0)
add("R6", R04, {"1":"P3V3","2":"ESP_EN"}, "10k", 2.6, 9.0, 90)
add("C6", C04, {"1":"ESP_EN","2":"GND"}, "1uF", 4.0, 9.0, 90)
add("R7", R04, {"1":"P3V3","2":"ESP_IO0"}, "10k", 5.4, 9.0, 90)
add("C7", C04, {"1":"P3V3","2":"GND"}, "100nF", 8.0, 7.0, 90)
add("C8", C04, {"1":"P3V3","2":"GND"}, "100nF", 8.0, 9.4, 90)
add("C9", C06, {"1":"P3V3","2":"GND"}, "10uF", 8.0, 12.2, 90)

# =============== RP2040 + флеш + кварц ===============
rp = {"57":"GND","19":"GND"}
for p in [1,10,22,33,42,49]: rp[str(p)] = "P3V3"           # IOVDD
rp.update({"43":"P3V3","44":"P3V3","48":"P3V3",             # ADC_AVDD, VREG_IN, USB_VDD
           "45":"DVDD","23":"DVDD","50":"DVDD",             # VREG_VOUT -> DVDD
           "20":"XIN","21":"XOUT","24":"RP_SWCLK","25":"RP_SWDIO","26":"RP_RUN",
           "46":"","47":"",                                 # USB RP2040 не используется (прошивка через SWD от ESP)
           "51":"QSPI_SD3","52":"QSPI_SCLK","53":"QSPI_SD0","54":"QSPI_SD2","55":"QSPI_SD1","56":"QSPI_SS",
           # rev3b: корпус повёрнут на 180°. Слева (к ESP): UART0 на GPIO28/29, SWD Flipper, ADC0 для LF_SENSE;
           # справа (к J3 у правого края): LF и 1-Wire; сверху: SWD/RUN и кварц; снизу: QSPI -> флеш.
           "40":"UART_R2E","41":"UART_E2R","34":"FP_SWC","35":"FP_SIO","38":"LF_SENSE",
           "4":"LF_CARRIER","5":"LF_LOADMOD","6":"LF_COMPIN","7":"OWIRE"})
add("U6", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm", rp, "RP2040", 35.4, 11.2, 180)
add("U7", "Package_SON:Winbond_USON-8-1EP_3x2mm_P0.5mm_EP0.2x1.6mm",
    {"1":"QSPI_SS","2":"QSPI_SD1","3":"QSPI_SD2","4":"GND","5":"QSPI_SD0","6":"QSPI_SCLK","7":"QSPI_SD3","8":"P3V3","9":"GND"},
    "W25Q16JVUXIQ", 36.15, 18.1, 90)                          # флеш прямо под выводами QSPI
add("Y2", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", {"1":"XIN","2":"GND","3":"XO_R","4":"GND"}, "12MHz", 41.9, 7.5, 0)
add("R40", R04, {"1":"XOUT","2":"XO_R"}, "1k", 38.6, 6.2, 0)
add("C50", C04, {"1":"XIN","2":"GND"}, "15pF", 41.15, 10.2, 270)
add("C51", C04, {"1":"XO_R","2":"GND"}, "15pF", 43.1, 10.4, 270)
add("R41", R04, {"1":"QSPI_SS","2":"RP_BOOT"}, "1k", 34.9, 21.35, 180)
add("C40", C04, {"1":"P3V3","2":"GND"}, "100nF", 29.6, 8.9, 180)
add("C48", C04, {"1":"DVDD","2":"GND"}, "100nF", 30.0, 16.6, 90)
add("C41", C04, {"1":"P3V3","2":"GND"}, "100nF", 31.0, 16.6, 90)
add("C47", C04, {"1":"DVDD","2":"GND"}, "100nF", 32.0, 16.6, 90)
add("C46", C04, {"1":"DVDD","2":"GND"}, "1uF", 33.0, 16.6, 90)
add("C43", C04, {"1":"P3V3","2":"GND"}, "100nF", 31.0, 18.5, 90)
add("C44", C04, {"1":"P3V3","2":"GND"}, "100nF", 39.0, 18.2, 270)
add("C49", C04, {"1":"P3V3","2":"GND"}, "100nF", 34.4, 17.4, 270)
add("C45", C04, {"1":"P3V3","2":"GND"}, "1uF", 33.0, 18.5, 90)

# =============== OLED (голая панель SSD1306, FPC 30 конт., шаг 0.7) ===============
OLEDN = {1:"GND",2:"OL_C2P",3:"OL_C2N",4:"OL_C1P",5:"OL_C1N",6:"P3V3",7:"",8:"GND",9:"P3V3",10:"GND",11:"P3V3",
         12:"GND",13:"GND",14:"OLED_RES",15:"GND",16:"GND",17:"GND",18:"I2C_SCL",19:"I2C_SDA",20:"I2C_SDA",
         21:"GND",22:"GND",23:"GND",24:"GND",25:"GND",26:"OL_IREF",27:"OL_VCOMH",28:"OL_VCC",29:"GND",30:"GND"}
add("J1", "CUSTOM:FPC30", {str(k):v for k,v in OLEDN.items()}, "OLED_SSD1306_FPC30", 22.0, 24.4, 0)
add("C30", C04, {"1":"OL_C1P","2":"OL_C1N"}, "1uF", 13.0, 27.6, 90)
add("C31", C04, {"1":"OL_C2P","2":"OL_C2N"}, "1uF", 14.6, 27.6, 90)
add("C32", C04, {"1":"P3V3","2":"GND"}, "1uF", 16.2, 27.6, 90)
add("C33", C06, {"1":"OL_VCC","2":"GND"}, "4.7uF", 27.4, 27.8, 90)
add("C34", C06, {"1":"OL_VCOMH","2":"GND"}, "4.7uF", 29.4, 27.8, 90)
add("R30", R04, {"1":"OL_IREF","2":"GND"}, "390k", 25.6, 27.6, 90)

# =============== кнопки ===============
for i,(sw,r,x) in enumerate([("SW1","R20",7.0),("SW2","R21",17.0),("SW3","R22",27.0),("SW4","R23",37.0)],1):
    add(sw, "Button_Switch_SMD:SW_SPST_TL3342", {"1":"BTN%d"%i,"2":"GND"}, "BTN%d"%i, x, 33.6, 0)
    add(r, R04, {"1":"P3V3","2":"BTN%d"%i}, "10k", x + (3.0 if i < 4 else -3.0), 37.6, 0)

# =============== microSD (нижняя сторона) ===============
add("SD1", "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5",
    {"2":"SD_CS","3":"SD_MOSI","4":"P3V3","5":"SD_SCK","6":"GND","7":"SD_MISO","1":"","8":"","9":"","10":"","SH":"GND"},
    "microSD", 35.6, 17.0, 180, "B")

# =============== Flipper 2x9 угловое гнездо (нижняя сторона, торец) ===============
FPNET = {1:"P5V",2:"SPI_MOSI",3:"SPI_MISO",4:"FP_PA4",5:"SPI_SCK",6:"FP_PB2",7:"FP_PC3",8:"GND",9:"P3V3",
         10:"FP_SWC",11:"GND",12:"FP_SIO",13:"FP_UART_TX",14:"FP_UART_RX",15:"I2C_SDA",16:"I2C_SCL",17:"OWIRE",18:"GND"}
odd = [1,3,5,7,9,11,13,15,17]; even = [2,4,6,8,10,12,14,16,18]
fpmap = {}
for i in range(9): fpmap[str(odd[i])] = FPNET[i+1]; fpmap[str(even[i])] = FPNET[i+10]
add("J4", "Connector_PinSocket_2.54mm:PinSocket_2x09_P2.54mm_Horizontal", fpmap, "FLIPPER_2x9_R", 42.0, 46.5, "BODY_DOWN", "B")

# =============== межплатные (SMD-площадки под шлейф 1.27) ===============
add("J2", "CUSTOM:PADS8", {"1":"P3V3","2":"GND","3":"SPI_SCK","4":"SPI_MOSI","5":"SPI_MISO","6":"RF_CS","7":"RF_IRQ","8":"RF_EN"},
    "TO_HF", 33.0, 54.0, 0)
add("J3", "CUSTOM:PADS8", {"1":"P3V3","2":"GND","3":"LF_CARRIER","4":"LF_LOADMOD","5":"LF_COMPIN","6":"LF_SENSE","7":"OWIRE","8":"GND"},
    "TO_LF", 42.4, 23.6, 90)                                # rev3b: у правого края, рядом с RP2040

HOLES = [(2.8, 2.8), (41.2, 2.8), (16.6, 53.6)]

# ------------------------------------------------------------------ сборка
board.SetCopperLayerCount(4)
ls = board.GetEnabledLayers(); ls.AddLayer(pcbnew.In1_Cu); ls.AddLayer(pcbnew.In2_Cu); board.SetEnabledLayers(ls)
netcache = {}
def net(n):
    if not n: return None
    if n not in netcache:
        ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni); netcache[n] = ni
    return netcache[n]

def pad_row(fp, n, pitch, pw, ph, num0=1):
    x0 = -(n - 1) * pitch / 2
    for i in range(n):
        p = pcbnew.PAD(fp); p.SetNumber(str(num0 + i)); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT); p.SetRoundRectRadiusRatio(0.25)
        p.SetSize(V(MM(pw), MM(ph))); p.SetLayerSet(pcbnew.PAD.SMDMask())
        p.SetPosition(V(MM(x0 + i * pitch), 0)); fp.Add(p)
    hw = (n - 1) * pitch / 2 + pw / 2 + 0.3; hh = ph / 2 + 0.3
    for layer, w in ((pcbnew.F_CrtYd, 0.05), (pcbnew.F_SilkS, 0.12)):
        s = pcbnew.PCB_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetStart(V(MM(-hw), MM(-hh))); s.SetEnd(V(MM(hw), MM(hh))); s.SetLayer(layer); s.SetWidth(MM(w)); fp.Add(s)

def custom(name):
    fp = pcbnew.FOOTPRINT(board); fp.SetFPID(pcbnew.LIB_ID("scud", name))
    if name == "FPC30":  pad_row(fp, 30, 0.7, 0.40, 2.0)      # пайка FPC панели (hot-bar/паяльник)
    if name == "PADS8":  pad_row(fp, 8, 1.27, 0.80, 2.0)      # шлейф 1.27 мм
    if name == "PADS2":  pad_row(fp, 2, 1.6, 1.0, 1.0)       # провода аккумулятора
    return fp

def load(fpid):
    lib, name = fpid.split(":", 1)
    if lib == "CUSTOM": return custom(name)
    return pcbnew.FootprintLoad(os.path.join(FPROOT, lib + ".pretty"), name)

def bbox_rel(fp):
    bb = fp.GetBoundingBox(False, False); c = fp.GetPosition()
    return (pcbnew.ToMM(bb.GetLeft() - c.x), pcbnew.ToMM(bb.GetTop() - c.y), pcbnew.ToMM(bb.GetRight() - c.x), pcbnew.ToMM(bb.GetBottom() - c.y))

def pads_center_rel(fp, names=None):
    xs = []; ys = []; c = fp.GetPosition()
    for p in fp.Pads():
        if names and p.GetNumber() not in names: continue
        xs.append(pcbnew.ToMM(p.GetPosition().x - c.x)); ys.append(pcbnew.ToMM(p.GetPosition().y - c.y))
    return (sum(xs) / len(xs), sum(ys) / len(ys)) if xs else (0, 0)

def orient(fp, mode):
    # перебор поворотов до выполнения условия (с учётом зеркалирования на B)
    for ang in (0, 90, 180, 270):
        fp.SetOrientationDegrees(ang)
        x0, y0, x1, y1 = bbox_rel(fp)
        if mode == "MOUTH_DOWN":   # USB: сигнальные пады сверху (внутрь платы), раструб к нижнему краю
            px, py = pads_center_rel(fp, ["A5", "B5", "A6", "B6"])
            if py < -2 and abs(px) < 1.5: return ang
        if mode == "BODY_DOWN":    # гнездо: корпус уходит к нижнему краю, ряд пинов по X
            px, py = pads_center_rel(fp)
            if y1 > 8 and abs(y1) > abs(y0) and (x1 - x0) > 20: return ang
        if mode == "ACT_LEFT":     # PCM12: рычажок к левому краю
            if x0 < -3.0 and x1 < 3.0: return ang
    raise RuntimeError("no orientation for %s %s" % (fp.GetReference(), mode))

placed = {}; nopad = []
for ref, c in comps.items():
    fp = load(c["fp"]); board.Add(fp)
    fp.SetReference(ref); fp.SetValue(c["value"])
    fp.SetPosition(V(MM(OX + c["x"]), MM(OY + c["y"])))
    if c["side"] == "B": fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
    if isinstance(c["rot"], str): orient(fp, c["rot"])
    else: fp.SetOrientationDegrees(c["rot"])
    for pad in fp.Pads():
        nm = pad.GetNumber()
        if nm in c["nets"]:
            nn = net(c["nets"][nm])
            if nn is not None: pad.SetNet(nn)
        elif nm: nopad.append(ref + "." + nm)
    placed[ref] = fp

for i, (x, y) in enumerate(HOLES, 1):
    fp = load("MountingHole:MountingHole_2.2mm_M2"); board.Add(fp); fp.SetReference("H%d" % i)
    fp.SetPosition(V(MM(OX + x), MM(OY + y)))

# контур 44x58, R2
def edge_line(a, b):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
    s.SetStart(V(MM(OX + a[0]), MM(OY + a[1]))); s.SetEnd(V(MM(OX + b[0]), MM(OY + b[1]))); board.Add(s)
def edge_arc(c, st, ang):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
    s.SetCenter(V(MM(OX + c[0]), MM(OY + c[1]))); s.SetStart(V(MM(OX + st[0]), MM(OY + st[1])))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True); board.Add(s)
r = 2.0
edge_line((r, 0), (W - r, 0)); edge_line((W, r), (W, L - r)); edge_line((W - r, L), (r, L)); edge_line((0, L - r), (0, r))
edge_arc((W - r, r), (W - r, 0), 90); edge_arc((W - r, L - r), (W, L - r), 90)
edge_arc((r, L - r), (r, L), 90); edge_arc((r, r), (0, r), 90)

# запрет меди под антенной ESP
def keepout(x0, y0, x1, y1):
    z = pcbnew.ZONE(board); z.SetIsRuleArea(True); z.SetLayerSet(pcbnew.LSET.AllCuMask())
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): ol.Append(MM(OX + x), MM(OY + y))
    board.Add(z)
keepout(9.6, 0.0, 26.4, 5.35)

pcbnew.SaveBoard(OUT, board)
print("parts:", len(placed), "nets:", len(netcache), "unassigned pads:", nopad)
for ref in ("J5", "J4", "SW5"):
    fp = placed[ref]; print(ref, "rot", fp.GetOrientationDegrees(), "bbox", [round(v, 2) for v in bbox_rel(fp)])
