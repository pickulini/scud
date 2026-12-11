# -*- coding: utf-8 -*-
# SCUD core rev3c «брусок»: 44x70 мм, 4 слоя, двусторонний монтаж.
# rev3c: ESP32-S3-WROOM-1-N8R2, экран 1.69" SPI, 4 кнопки справа, защита USB и гнезда Flipper, шлейф HF 10 конт.
# RP2040 (QFN-56) + W25Q16 + 12 МГц вместо RP2040-Zero; голая панель OLED SSD1306 (FPC 30 конт.);
# низкие кнопки TL3342; USB-C, microSD и угловое гнездо Flipper 2x9 — на нижней стороне.
# Запуск (KiCad python): gen_core3.py <out.kicad_pcb>
import sys, os, math
import pcbnew
from pcbnew import FromMM as MM, VECTOR2I as V

FPROOT = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OUT = sys.argv[1]
W, L = 44.0, 70.0
OX, OY = 100.0, 100.0
board = pcbnew.BOARD()

R04 = "Resistor_SMD:R_0402_1005Metric"; C04 = "Capacitor_SMD:C_0402_1005Metric"
C06 = "Capacitor_SMD:C_0603_1608Metric"; C08 = "Capacitor_SMD:C_0805_2012Metric"
LED = "LED_SMD:LED_0603_1608Metric"; L1210 = "Inductor_SMD:L_1210_3225Metric"

comps = {}   # ref -> dict(fp, nets, value, x, y, rot, side)
def add(ref, fp, nets, value, x, y, rot=0, side="F"):
    comps[ref] = dict(fp=fp, nets=nets, value=value, x=x, y=y, rot=rot, side=side)


DY = 12.0   # силовой блок rev3b сдвинут вниз на 12 мм (сверху теперь экран)
def addp(ref, fp, nets, value, x, y, rot=0, side="F"):
    add(ref, fp, nets, value, x, y + DY, rot, side)

# =============== питание: USB-C, защита USB, зарядка, 3V3, 5V ===============
add("J5", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
    {"A1":"GND","B1":"GND","A12":"GND","B12":"GND","SH":"GND","A4":"VBUS_C","B4":"VBUS_C","A9":"VBUS_C","B9":"VBUS_C",
     "A5":"CC1","B5":"CC2","A6":"USB_DP","B6":"USB_DP","A7":"USB_DN","B7":"USB_DN","A8":"","B8":""},
    "USB-C 16P", 9.0, 54.2 + DY, "MOUTH_DOWN", "B")
# rev3c: защита USB — самовосстанавливающийся предохранитель, TVS на VBUS, USBLC6 на D+/D-
add("F1", "Fuse:Fuse_1206_3216Metric", {"1":"VBUS_C","2":"VBUS"}, "1206L110/16WR", 3.6, 58.4, 90, "B")
add("D5", "Diode_SMD:D_SOD-323", {"1":"VBUS","2":"GND"}, "SMF5.0A/ESD 5V", 6.2, 58.0, 90, "B")
add("U8", "Package_TO_SOT_SMD:SOT-23-6", {"1":"USB_DN","6":"USB_DN","3":"USB_DP","4":"USB_DP","2":"GND","5":"VBUS"},
    "USBLC6-2SC6", 9.6, 58.4, 0, "B")
addp("R10", R04, {"1":"CC1","2":"GND"}, "5.1k", 19.2, 49.2, 0)
addp("R11", R04, {"1":"CC2","2":"GND"}, "5.1k", 19.2, 50.4, 0)
addp("U3", "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm",
    {"1":"TEMP","2":"CHG_PROG","3":"GND","4":"VBUS","5":"VBAT","6":"CHG_STBY","7":"CHG_CHRG","8":"VBUS","9":"GND"},
    "TP4056", 16.6, 41.8, 0)
addp("R12", R04, {"1":"CHG_PROG","2":"GND"}, "2k", 13.2, 46.4, 90)
addp("R13", R04, {"1":"VBUS","2":"TEMP"}, "10k", 14.6, 46.4, 90)
addp("R14", R04, {"1":"TEMP","2":"GND"}, "10k", 16.0, 46.4, 90)
addp("C10", C04, {"1":"VBUS","2":"GND"}, "1uF", 17.4, 46.4, 90)
addp("C11", C06, {"1":"VBAT","2":"GND"}, "10uF", 19.2, 46.6, 90)
addp("R15", R04, {"1":"VBUS","2":"CHRG_A"}, "1k", 21.6, 55.6, 0)
addp("D3", LED, {"2":"CHRG_A","1":"CHG_CHRG"}, "RED", 21.6, 53.4, 180)
addp("R16", R04, {"1":"VBUS","2":"STBY_A"}, "1k", 24.8, 55.6, 0)
addp("D4", LED, {"2":"STBY_A","1":"CHG_STBY"}, "GRN", 24.8, 53.4, 180)
addp("U4", "Package_TO_SOT_SMD:SOT-23-6", {"1":"G_DIS","2":"GND","3":"G_CHG","4":"","5":"DW_VDD","6":"BM"},
    "DW01A", 23.8, 44.0, 0)
addp("Q1", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm",
    {"1":"PMID","8":"PMID","2":"BM","3":"BM","4":"G_DIS","5":"G_CHG","6":"GND","7":"GND"}, "FS8205A", 24.6, 40.4, 0)
addp("R17", R04, {"1":"VBAT","2":"DW_VDD"}, "1k", 26.9, 44.1, 180)
addp("C12", C04, {"1":"DW_VDD","2":"BM"}, "100nF", 26.9, 43.0, 0)
addp("BT1", "CUSTOM:PADS2", {"1":"VBAT","2":"BM"}, "LiPo", 23.2, 37.7, 0)
add("SW5", "Button_Switch_SMD:SW_SPDT_PCM12", {"1":"VBAT","2":"EN33","3":""}, "SW_SLIDE", 3.0, 44.6, "ACT_LEFT")
addp("R18", R04, {"1":"EN33","2":"GND"}, "100k", 10.0, 51.2, 0)
addp("U2", "Package_SON:VSON-14-1EP_3x4.45mm_P0.65mm_EP1.6x4.2mm",
    {"1":"VBAT","10":"VBAT","11":"VBAT","2":"GND","15":"GND","3":"FB33","4":"P3V3","5":"P3V3","6":"SW33B","7":"SW33B",
     "8":"SW33A","9":"SW33A","12":"EN33","13":"GND","14":"NC_PG"}, "TPS63020", 5.8, 42.8, 0)
addp("L1", L1210, {"1":"SW33A","2":"SW33B"}, "1.5uH", 10.3, 42.6, 90)
addp("C1", C08, {"1":"VBAT","2":"GND"}, "10uF", 1.9, 43.4, 90)
addp("C52", C04, {"1":"VBAT","2":"GND"}, "100nF", 2.6, 40.945, 180)
addp("C2", C08, {"1":"P3V3","2":"GND"}, "22uF", 9.6, 46.9, 0)
addp("C13", C08, {"1":"P3V3","2":"GND"}, "22uF", 9.6, 49.0, 0)
addp("R1", R04, {"1":"P3V3","2":"FB33"}, "560k", 4.0, 39.4, 0)
addp("R2", R04, {"1":"FB33","2":"GND"}, "100k", 6.2, 39.4, 0)
addp("U5", "Package_TO_SOT_SMD:SOT-563", {"1":"FB5","2":"EN5","3":"VBAT","4":"GND","5":"SW5N","6":"P5V"},
    "TPS61023", 30.2, 41.6, 0)
addp("L2", L1210, {"1":"VBAT","2":"SW5N"}, "1uH", 33.8, 41.6, 90)
addp("C3", C08, {"1":"VBAT","2":"GND"}, "10uF", 30.0, 44.6, 0)
addp("C4", C08, {"1":"P5V","2":"GND"}, "22uF", 37.2, 41.6, 90)
addp("C5", C08, {"1":"P5V","2":"GND"}, "22uF", 39.6, 41.6, 90)
addp("R3", R04, {"1":"P5V","2":"FB5"}, "750k", 42.4, 40.0, 0)
addp("R4", R04, {"1":"FB5","2":"GND"}, "100k", 42.4, 41.6, 0)
addp("R5", R04, {"1":"EN5","2":"GND"}, "100k", 42.4, 43.2, 0)

# =============== ESP32-S3-WROOM-1-N8R2 (антенна за верхним краем на 0.65 мм) ===============
ESPX, ESPY = 13.0, 12.1
esp = {"1":"GND","40":"GND","41":"GND","2":"P3V3","3":"ESP_EN",
 # левый столбец: шина HF (SPI2 + управление nRF24/CC1101), Flipper PC3, USB
 "4":"SPI_SCK","5":"SPI_MOSI","6":"SPI_MISO","7":"RF_CS","8":"RF_IRQ","9":"RF_EN","10":"CC_CS","11":"CC_GDO0",
 "12":"FP_PC3","13":"USB_DN","14":"USB_DP",   # Flipper PA4 -> CC_CS, PB2 -> CC_GDO0 (прямой режим CC1101)
 # нижний ряд: экран, кнопки, I2C Flipper. IO45 (строб VDD_SPI) = LCD_DC, IO46 = EN5 (подтяжка к GND)
 "15":"LCD_CS","16":"EN5","17":"LCD_RST","18":"LCD_BL","19":"BTN1","20":"BTN2","21":"BTN3","22":"BTN4",
 "23":"I2C_SDA","24":"I2C_SCL","25":"LCD_TE","26":"LCD_DC",
 # правый столбец: к RP2040 (SWD, RUN, BOOT, UART), microSD; UART0 -> Flipper (прошивка ESP с Flipper)
 "27":"ESP_IO0","28":"RP_RUN","29":"RP_SWCLK","30":"RP_SWDIO","31":"UART_E2R","32":"UART_R2E",
 "33":"SD_CS","34":"SD_MISO","35":"SD_MOSI","36":"FP_UART_TX","37":"FP_UART_RX","38":"RP_BOOT","39":"SD_SCK"}
add("U1", "RF_Module:ESP32-S3-WROOM-1", esp, "ESP32-S3-WROOM-1-N8R2", ESPX, ESPY, 0)
# обвязка ESP — на нижней стороне под модулем
add("C9", C06, {"1":"P3V3","2":"GND"}, "10uF", 6.4, 8.6, 90, "B")
add("C7", C04, {"1":"P3V3","2":"GND"}, "100nF", 7.8, 8.6, 90, "B")
add("C8", C04, {"1":"P3V3","2":"GND"}, "100nF", 8.9, 8.6, 90, "B")
add("R6", R04, {"1":"P3V3","2":"ESP_EN"}, "10k", 6.4, 11.4, 90, "B")
add("C6", C04, {"1":"ESP_EN","2":"GND"}, "1uF", 7.6, 11.4, 90, "B")
add("R7", R04, {"1":"P3V3","2":"ESP_IO0"}, "10k", 19.6, 21.6, 90, "B")

# =============== RP2040 + флеш + кварц (блок rev3b без изменений) ===============
rp = {"57":"GND","19":"GND"}
for p in [1,10,22,33,42,49]: rp[str(p)] = "P3V3"
rp.update({"43":"P3V3","44":"P3V3","48":"P3V3",
           "45":"DVDD","23":"DVDD","50":"DVDD",
           "20":"XIN","21":"XOUT","24":"RP_SWCLK","25":"RP_SWDIO","26":"RP_RUN",
           "46":"","47":"",
           "51":"QSPI_SD3","52":"QSPI_SCLK","53":"QSPI_SD0","54":"QSPI_SD2","55":"QSPI_SD1","56":"QSPI_SS",
           "40":"UART_R2E","41":"UART_E2R","34":"FP_SWC","35":"FP_SIO","38":"LF_SENSE",
           "4":"LF_CARRIER","5":"LF_LOADMOD","6":"LF_COMPIN","7":"OWIRE",
           })                                                   # GPIO18 (вывод 29) свободен
add("U6", "Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm", rp, "RP2040", 35.4, 11.2, 180)
add("U7", "Package_SON:Winbond_USON-8-1EP_3x2mm_P0.5mm_EP0.2x1.6mm",
    {"1":"QSPI_SS","2":"QSPI_SD1","3":"QSPI_SD2","4":"GND","5":"QSPI_SD0","6":"QSPI_SCLK","7":"QSPI_SD3","8":"P3V3","9":"GND"},
    "W25Q16JVUXIQ", 36.15, 18.1, 90)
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

# =============== экран 1.69" 240x280 ST7789 (SPI), FPC 12 конт. 0.5 мм, шлейф подогнут под экран ===============
LCDX0, LCDY0, LCDW, LCDH = 1.5, 6.2, 30.07, 37.43        # контур модуля экрана (слой Fab/Silk)
LCDN = {1:"GND",2:"LCD_RST",3:"SD_MOSI",4:"SD_SCK",5:"LCD_CS",6:"LCD_DC",7:"LCD_TE",8:"GND",9:"P3V3",10:"LCD_LEDA",11:"LCD_LEDK",12:"GND"}
J1N = {str(k): v for k, v in LCDN.items()}; J1N["MP"] = "GND"
add("J1", "Connector_FFC-FPC:Hirose_FH12-12S-0.5SH_1x12-1MP_P0.50mm_Horizontal", J1N, "FH12-12S-0.5SH", 16.5, 31.0, 0)
add("C60", C04, {"1":"P3V3","2":"GND"}, "1uF", 23.4, 29.0, 90)
add("C61", C04, {"1":"P3V3","2":"GND"}, "100nF", 24.5, 29.0, 90)
add("R60", C06.replace("Capacitor","Resistor").replace("C_0603","R_0603"), {"1":"P3V3","2":"LCD_LEDA"}, "10R", 24.4, 33.2, 0)
add("Q2", "Package_TO_SOT_SMD:SOT-23", {"1":"LCD_BL","2":"GND","3":"LCD_LEDK"}, "AO3400A", 27.4, 30.2, 0)
add("R61", R04, {"1":"LCD_BL","2":"GND"}, "100k", 27.8, 33.2, 0)

# =============== кнопки (столбец справа от экрана) ===============
BTNX = 36.7
for i, (sw, r, y) in enumerate([("SW1","R20",29.4),("SW2","R21",35.45),("SW3","R22",41.5),("SW4","R23",47.55)], 1):
    add(sw, "Button_Switch_SMD:SW_SPST_TL3342", {"1":"BTN%d"%i,"2":"GND"}, "BTN%d"%i, BTNX, y, 0)
    add(r, R04, {"1":"P3V3","2":"BTN%d"%i}, "10k", 9.4 + 1.2 * i, 28.6, 90, "B")   # у выводов ESP

# =============== microSD (нижняя сторона) ===============
add("SD1", "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5",
    {"2":"SD_CS","3":"SD_MOSI","4":"P3V3","5":"SD_SCK","6":"GND","7":"SD_MISO","1":"","8":"","9":"","10":"","SH":"GND"},
    "microSD", 34.8, 38.5, "ENTRY_RIGHT", "B")   # rev3c: щель для карты в правой стенке, за кнопками

# =============== Flipper 2x9 угловое гнездо (нижняя сторона, торец) + защита ===============
FPNET = {1:"P5V",2:"J_MOSI",3:"J_MISO",4:"J_PA4",5:"J_SCK",6:"J_PB2",7:"J_PC3",8:"GND",9:"P3V3",
         10:"J_SWC",11:"GND",12:"J_SIO",13:"J_TX",14:"J_RX",15:"J_SDA",16:"J_SCL",17:"J_OWIRE",18:"GND"}
odd = [1,3,5,7,9,11,13,15,17]; even = [2,4,6,8,10,12,14,16,18]
fpmap = {}
for i in range(9): fpmap[str(odd[i])] = FPNET[i+1]; fpmap[str(even[i])] = FPNET[i+10]
add("J4", "Connector_PinSocket_2.54mm:PinSocket_2x09_P2.54mm_Horizontal", fpmap, "FLIPPER_2x9_R", 42.0, 46.5 + DY, "BODY_DOWN", "B")
# последовательные 100 Ом (сборки 4x0402) и TVS-сборки TPD4E05U06 (USON-10, проходная разводка)
PROT = [("FP_SWC","J_SWC"),("SPI_MOSI","J_MOSI"),("SPI_MISO","J_MISO"),("FP_SIO","J_SIO"),      # RN1/U9 у выводов 1-3/10-12
        ("CC_CS","J_PA4"),("FP_UART_TX","J_TX"),("SPI_SCK","J_SCK"),("FP_UART_RX","J_RX"),   # RN2/U10 у 4-5/13-14
        ("CC_GDO0","J_PB2"),("I2C_SDA","J_SDA"),("FP_PC3","J_PC3"),("I2C_SCL","J_SCL")]       # RN3/U11 у 6-7/15-16
for k in range(3):
    grp = PROT[4*k:4*k+4]; x = 38.6 - 6.0 * k
    rn = {}; esd = {"3":"GND","8":"GND"}
    for i, (a, j) in enumerate(grp):
        rn[str(i+1)] = a; rn[str(8-i)] = j
    for pin, flow, (a, j) in zip(("1","2","4","5"), ("10","9","7","6"), grp):
        esd[pin] = j; esd[flow] = j
    add("RN%d" % (k+1), "Resistor_SMD:R_Array_Convex_4x0402", rn, "4x100R", x, 55.0, 0, "B")
    add("U%d" % (9+k), "Package_SON:USON-10_2.5x1.0mm_P0.5mm", esd, "TPD4E05U06", x + 2.4, 55.0, 0, "B")
add("R50", R04, {"1":"OWIRE","2":"J_OWIRE"}, "100R", 23.6, 55.0, 90, "B")
add("D6", "Diode_SMD:D_SOD-923", {"1":"J_OWIRE","2":"GND"}, "ESD9B3.3ST5G", 24.9, 55.0, 90, "B")
add("C70", C04, {"1":"P3V3","2":"GND"}, "100nF", 21.7, 55.4, 90, "B")
add("C71", C04, {"1":"P5V","2":"GND"}, "100nF", 43.1, 53.0, 90, "B")

# =============== межплатные (SMD-площадки под шлейф 1.27) ===============
add("J2", "CUSTOM:PADS10", {"1":"P3V3","2":"GND","3":"SPI_SCK","4":"SPI_MOSI","5":"SPI_MISO","6":"RF_CS","7":"RF_IRQ","8":"RF_EN",
    "9":"CC_CS","10":"CC_GDO0"}, "TO_HF", 1.6, 33.5, 90)   # rev3c: у левого края рядом с выводами шины HF у ESP (шлейф к J1 платы HF у её левого края)
add("J3", "CUSTOM:PADS8", {"1":"P3V3","2":"GND","3":"LF_CARRIER","4":"LF_LOADMOD","5":"LF_COMPIN","6":"LF_SENSE","7":"OWIRE","8":"GND"},
    "TO_LF", 42.4, 23.6, 90)

HOLES = [(24.4, 46.2), (41.2, 2.8), (16.6, 53.6 + DY)]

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
    if name == "PADS10": pad_row(fp, 10, 1.27, 0.80, 2.0)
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
        if mode == "ENTRY_RIGHT":  # microSD: контакты внутрь платы, вход карты к правому краю
            px, py = pads_center_rel(fp, [str(i) for i in range(1, 10)])
            if px < -5 and abs(py) < 4: return ang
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
    if ref == "U1":   # мелкие (0.2) переходные из посадочного WROOM убираем — свои 0.3 мм ставятся ниже
        for pad in list(fp.Pads()):
            if pad.HasHole(): fp.Remove(pad)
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
# запрет меди под антенной задаёт сам посадочный WROOM-1 (до y=5.35 по всей ширине)
# контур модуля экрана на Fab и Silk (для корпуса и сборки)
for layer, w in ((pcbnew.F_Fab, 0.1), (pcbnew.Cmts_User, 0.1)):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(layer); s.SetWidth(MM(w))
    s.SetStart(V(MM(OX + LCDX0), MM(OY + LCDY0))); s.SetEnd(V(MM(OX + LCDX0 + LCDW), MM(OY + LCDY0 + LCDH))); board.Add(s)

# GND-переходные в центральной площадке WROOM (3.9x3.9 вокруг (-1.5, 2.46) от центра модуля)
for dx in (-1.1, 0.0, 1.1):
    for dy in (-1.1, 0.0, 1.1):
        v = pcbnew.PCB_VIA(board); v.SetPosition(V(MM(OX + ESPX - 1.5 + dx), MM(OY + ESPY + 2.46 + dy)))
        v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(net("GND")); v.SetLocked(True); board.Add(v)
pcbnew.SaveBoard(OUT, board)
print("parts:", len(placed), "nets:", len(netcache), "unassigned pads:", nopad)
for ref in ("J5", "J4", "SW5", "U1", "J1", "SD1"):
    fp = placed[ref]; print(ref, "rot", fp.GetOrientationDegrees(), "bbox", [round(v, 2) for v in bbox_rel(fp)])
