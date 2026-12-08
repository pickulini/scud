# -*- coding: utf-8 -*-
# SCUD core rev2: питание USB-C + TP4056 + защита DW01A/8205A, 3V3 (TPS63020),
# 5V boost (TPS61023), ESP32-S3-MINI-1 + RP2040-Zero (плоский монтаж), Flipper 2x9,
# межплатные 1.27мм к HF/LF. Сборка netlist->плата (footprints+сети), без схемы.
# Запуск (KiCad python): gen_core2.py <out.kicad_pcb>
import sys, os, math
import pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V

FPROOT = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OUT = sys.argv[1]
board = pcbnew.BOARD()

# ---- компоненты: ref -> (lib:fp, {padname: net}) ----
R04 = "Resistor_SMD:R_0402_1005Metric"
R06 = "Resistor_SMD:R_0603_1608Metric"
C04 = "Capacitor_SMD:C_0402_1005Metric"
C06 = "Capacitor_SMD:C_0603_1608Metric"
C08 = "Capacitor_SMD:C_0805_2012Metric"
LED = "LED_SMD:LED_0603_1608Metric"
SOT235 = "Package_TO_SOT_SMD:SOT-23-5"
SOT236 = "Package_TO_SOT_SMD:SOT-23-6"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
TSSOP8 = "Package_SO:TSSOP-8_3x3mm_P0.65mm"
SOT563 = "Package_TO_SOT_SMD:SOT-563"
VSON14 = "Package_SON:VSON-14-1EP_3x4.45mm_P0.65mm_EP1.6x4.2mm"
L1210 = "Inductor_SMD:L_1210_3225Metric"
USBC = "Connector_USB:USB_C_Receptacle_GCT_USB4085"

comps = {}
def add(ref, fp, netmap, value=""):
    comps[ref] = {"fp": fp, "nets": netmap, "value": value}

# ---------------- USB-C + зарядка ----------------
add("J5", USBC, {"A1":"GND","B1":"GND","A12":"GND","B12":"GND","SH":"GND",
                 "A4":"VBUS","B4":"VBUS","A9":"VBUS","B9":"VBUS",
                 "A5":"CC1","B5":"CC2","A6":"USB_DP","B6":"USB_DP","A7":"USB_DN","B7":"USB_DN",
                 "A8":"","B8":""}, "USB-C")
add("R10", R04, {"1":"CC1","2":"GND"}, "5.1k")
add("R11", R04, {"1":"CC2","2":"GND"}, "5.1k")
# TP4056 SOIC-8: 1 TEMP,2 PROG,3 GND,4 VCC,5 BAT,6 /STDBY,7 /CHRG,8 CE
add("U3", SOIC8, {"1":"TEMP","2":"CHG_PROG","3":"GND","4":"VBUS","5":"VBAT",
                  "6":"CHG_STBY","7":"CHG_CHRG","8":"VBUS"}, "TP4056")
add("R12", R04, {"1":"CHG_PROG","2":"GND"}, "2k")       # ~580 mA
add("R13", R04, {"1":"VBUS","2":"TEMP"}, "10k")          # TEMP делитель -> середина = OK
add("R14", R04, {"1":"TEMP","2":"GND"}, "10k")
add("R15", R04, {"1":"VBUS","2":"CHRG_A"}, "1k")
add("D3", LED, {"2":"CHRG_A","1":"CHG_CHRG"}, "RED")     # /CHRG low = charging
add("R16", R04, {"1":"VBUS","2":"STBY_A"}, "1k")
add("D4", LED, {"2":"STBY_A","1":"CHG_STBY"}, "GRN")     # /STDBY low = done
add("C10", C04, {"1":"VBUS","2":"GND"}, "1uF")
add("C11", C06, {"1":"VBAT","2":"GND"}, "10uF")

# ---------------- защита LiPo: DW01A + 8205A ----------------
# DW01A SOT-23-6: 1 DOUT(OD),2 VM,3 COUT(OC),4 NC,5 VDD,6 VSS
add("U4", SOT236, {"1":"G_DIS","2":"GND","3":"G_CHG","4":"","5":"DW_VDD","6":"BM"}, "DW01A")
# 8205A TSSOP-8: D=1,8 ; S1=2,3 ; G1=4 ; G2=5 ; S2=6,7
add("Q1", TSSOP8, {"1":"PMID","8":"PMID","2":"BM","3":"BM","4":"G_DIS","5":"G_CHG","6":"GND","7":"GND"}, "8205A")
add("R17", R04, {"1":"VBAT","2":"DW_VDD"}, "1k")
add("C12", C04, {"1":"DW_VDD","2":"BM"}, "100nF")

# ---------------- аккумулятор + слайд-выключатель + 3V3 (TPS63020) ----------------
add("BT1", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", {"1":"VBAT","2":"BM"}, "LiPo_JST")
add("SW5", "Button_Switch_SMD:SW_SPDT_PCM12", {"1":"VBAT","2":"VSYS","3":"NC_SW"}, "SW_SLIDE")
add("U2", VSON14, {"1":"VSYS","10":"VSYS","11":"VSYS","2":"GND","15":"GND","3":"FB33",
                   "4":"P3V3","5":"P3V3","6":"SW33B","7":"SW33B","8":"SW33A","9":"SW33A",
                   "12":"VSYS","13":"GND","14":"NC_PG"}, "TPS63020")
add("L1", L1210, {"1":"SW33A","2":"SW33B"}, "1.5uH")
add("C1", C08, {"1":"VSYS","2":"GND"}, "10uF")
add("C2", C08, {"1":"P3V3","2":"GND"}, "22uF")
add("R1", R04, {"1":"P3V3","2":"FB33"}, "560k")
add("R2", R04, {"1":"FB33","2":"GND"}, "100k")

# ---------------- 5V boost (TPS61023 SOT-563) ----------------
# 1 FB,2 EN,3 VIN,4 GND,5 SW,6 VOUT
add("U5", SOT563, {"1":"FB5","2":"EN5","3":"VSYS","4":"GND","5":"SW5N","6":"P5V"}, "TPS61023")
add("L2", L1210, {"1":"VSYS","2":"SW5N"}, "1uH")
add("C3", C08, {"1":"VSYS","2":"GND"}, "10uF")
add("C4", C08, {"1":"P5V","2":"GND"}, "22uF")
add("C5", C08, {"1":"P5V","2":"GND"}, "22uF")
add("R3", R04, {"1":"P5V","2":"FB5"}, "750k")
add("R4", R04, {"1":"FB5","2":"GND"}, "100k")
add("R5", R04, {"1":"EN5","2":"GND"}, "100k")   # default off

# ---------------- ESP32-S3-MINI-1 (fp ESP32-S2-MINI-1), по номерам падов rev1 ----------------
ESP = "RF_Module:ESP32-S2-MINI-1"
esp = {"3":"P3V3"}
for p in [1,2,42,43,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65]:
    esp[str(p)] = "GND"
esp.update({
 "8":"BTN1","9":"BTN2","10":"BTN3","11":"BTN4",
 "12":"I2C_SDA","22":"I2C_SCL",
 "13":"RF_IRQ","14":"RF_CS","28":"RF_EN",
 "15":"SPI_MOSI","16":"SPI_SCK","17":"SPI_MISO",
 "29":"SD_CS","31":"SD_MOSI","32":"SD_SCK","33":"SD_MISO",
 "21":"UART_E2R","20":"UART_R2E",
 "5":"FP_UART_TX","6":"FP_UART_RX","7":"FP_PA4","18":"FP_PB2","19":"FP_PC3","25":"EN5",
 "45":"ESP_EN","4":"ESP_IO0","24":"USB_DP","23":"USB_DN",
})
add("U1", ESP, esp, "ESP32-S3-MINI-1")
add("R6", R04, {"1":"P3V3","2":"ESP_EN"}, "10k")
add("C6", C04, {"1":"ESP_EN","2":"GND"}, "1uF")
add("R7", R04, {"1":"P3V3","2":"ESP_IO0"}, "10k")
add("C7", C04, {"1":"P3V3","2":"GND"}, "100nF")
add("C8", C04, {"1":"P3V3","2":"GND"}, "100nF")
add("C9", C04, {"1":"P3V3","2":"GND"}, "100nF")

# ---------------- microSD ----------------
SDFP = "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5"
add("SD1", SDFP, {"2":"SD_CS","3":"SD_MOSI","4":"P3V3","5":"SD_SCK","6":"GND","7":"SD_MISO",
                  "1":"","8":"","9":"","10":"","SH":"GND"}, "microSD")

# ---------------- OLED, кнопки ----------------
add("J1", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
    {"1":"P3V3","2":"GND","3":"I2C_SCL","4":"I2C_SDA"}, "OLED_I2C")
for i,(sw,r) in enumerate([("SW1","R20"),("SW2","R21"),("SW3","R22"),("SW4","R23")],1):
    add(sw, "Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92", {"1":"BTN%d"%i,"2":"GND"}, "BTN%d"%i)
    add(r, R04, {"1":"P3V3","2":"BTN%d"%i}, "10k")

# ---------------- Flipper 2x9 ----------------
# физ. сетка 2x9: нечётные пады = левый столбец (FP1..FP9), чётные = правый (FP10..FP18)
FPNET = {1:"P5V",2:"SPI_MOSI",3:"SPI_MISO",4:"FP_PA4",5:"SPI_SCK",6:"FP_PB2",7:"FP_PC3",
         8:"GND",9:"P3V3",10:"FP_SWC",11:"GND",12:"FP_SIO",13:"FP_UART_TX",14:"FP_UART_RX",
         15:"I2C_SDA",16:"I2C_SCL",17:"OWIRE",18:"GND"}
odd = [1,3,5,7,9,11,13,15,17]; even=[2,4,6,8,10,12,14,16,18]
fpmap = {}
for i,fpnum in enumerate(range(1,10)):   fpmap[str(odd[i])] = FPNET[fpnum]
for i,fpnum in enumerate(range(10,19)):  fpmap[str(even[i])] = FPNET[fpnum]
add("J4", "Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Vertical", fpmap, "FLIPPER_GPIO")

# ---------------- межплатные 1.27мм ----------------
# к HF: SPI(SCK,MOSI,MISO),RF_CS,RF_IRQ,RF_EN,3V3,GND
add("J2", "Connector_PinHeader_1.27mm:PinHeader_1x08_P1.27mm_Vertical",
    {"1":"P3V3","2":"GND","3":"SPI_SCK","4":"SPI_MOSI","5":"SPI_MISO","6":"RF_CS","7":"RF_IRQ","8":"RF_EN"}, "TO_HF")
# к LF: LF_CARRIER,LF_LOADMOD,LF_COMPIN,LF_SENSE,OWIRE,3V3,GND,(GND)
add("J3", "Connector_PinHeader_1.27mm:PinHeader_1x08_P1.27mm_Vertical",
    {"1":"P3V3","2":"GND","3":"LF_CARRIER","4":"LF_LOADMOD","5":"LF_COMPIN","6":"LF_SENSE","7":"OWIRE","8":"GND"}, "TO_LF")

# ---------------- RP2040-Zero (плоский монтаж) ----------------
def make_rp2040_zero():
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID("scud", "RP2040_Zero_Flat"))
    L = ["5V","GND","P3V3","GP29","GP28","GP27","GP26","GP15","GP14"]       # левый столбец сверху вниз
    Rn = ["GP0","GP1","GP2","GP3","GP4","GP5","GP6","GP7","GP8"]            # правый столбец сверху вниз
    def pad(name, x, y):
        p = pcbnew.PAD(fp); p.SetNumber(name)
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
        p.SetSize(V(MM(2.2), MM(1.5))); p.SetRoundRectRadiusRatio(0.2)
        p.SetLayerSet(pcbnew.PAD.SMDMask())
        p.SetPosition(V(MM(x), MM(y))); fp.Add(p)
    y0 = -10.16
    for i,n in enumerate(L):  pad(n, -8.0, y0 + i*2.54)
    for i,n in enumerate(Rn): pad(n,  8.0, y0 + i*2.54)
    # контур на F.Fab/SilkS 18x23.5
    for layer in (pcbnew.F_Fab, pcbnew.F_SilkS):
        s = pcbnew.PCB_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetStart(V(MM(-9), MM(-11.75))); s.SetEnd(V(MM(9), MM(11.75)))
        s.SetLayer(layer); s.SetWidth(MM(0.12)); s.SetFilled(False); fp.Add(s)
    # маркер 1 пина
    t = pcbnew.PCB_TEXT(fp); t.SetText("RP2040-Zero"); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(V(MM(1.0),MM(1.0))); t.SetTextThickness(MM(0.15)); t.SetPosition(V(0,0)); fp.Add(t)
    fp.SetReference("A1"); fp.SetValue("RP2040-Zero")
    return fp

RPNET = {"5V":"","GND":"GND","P3V3":"P3V3","GP29":"","GP28":"","GP27":"","GP26":"","GP15":"","GP14":"",
         "GP0":"UART_R2E","GP1":"UART_E2R","GP2":"LF_CARRIER","GP3":"LF_LOADMOD","GP4":"LF_COMPIN",
         "GP5":"LF_SENSE","GP6":"OWIRE","GP7":"FP_SWC","GP8":"FP_SIO"}

# ---------------- сборка платы ----------------
board.SetCopperLayerCount(4)
ls = board.GetEnabledLayers(); ls.AddLayer(pcbnew.In1_Cu); ls.AddLayer(pcbnew.In2_Cu)
board.SetEnabledLayers(ls)

netcache = {}
def net(n):
    if n == "" or n is None: return None
    if n not in netcache:
        ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni); netcache[n] = ni
    return netcache[n]

placed = {}; missing = []; nopad = []
n = len(comps) + 1; cols = int(math.ceil(math.sqrt(n))); step = MM(18); i = 0
def place_fp(fp, ref, netmap):
    global i
    board.Add(fp)
    fp.SetPosition(V((i % cols)*step + MM(20), (i // cols)*step + MM(20)))
    fp.SetReference(ref)
    for pad in fp.Pads():
        nm = pad.GetName()
        if nm in netmap:
            nn = net(netmap[nm])
            if nn is not None: pad.SetNet(nn)
        elif nm not in ("",) and nm not in netmap:
            nopad.append(ref+"."+nm)
    placed[ref] = fp; i += 1

for ref, c in comps.items():
    lib, name = c["fp"].split(":",1)
    fp = pcbnew.FootprintLoad(os.path.join(FPROOT, lib+".pretty"), name)
    if fp is None: missing.append(ref+":"+c["fp"]); continue
    fp.SetValue(c["value"])
    place_fp(fp, ref, c["nets"])

# RP2040-Zero
rp = make_rp2040_zero(); place_fp(rp, "A1", RPNET)

pcbnew.SaveBoard(OUT, board)
print("comps:", len(comps)+1, "| placed:", len(placed), "| missing:", missing)
print("pads w/o net (first 20):", nopad[:20])
print("nets:", len(netcache))
print("OUT:", OUT)
