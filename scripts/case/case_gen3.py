# -*- coding: utf-8 -*-
# Генератор геометрии корпуса SCUD rev3c (чистый Python).
# Система координат = координаты платы core: X вправо (0..44), Y вниз (0..70, от края с антенной ESP к USB-C/гнезду
# Flipper), Z — от наружной поверхности задней крышки к лицевой панели. Все размеры в мм.
# Деталь = список операций ('add'|'sub', примитив), применяемых по порядку.
#   ('box', x0,y0,z0, x1,y1,z1) ; ('cyl', axis, a, b, r, t0, t1) ; ('cone', x,y,z0,r0,z1,r1) ; ('rrect', x0,y0,x1,y1,r,z0,z1)
#   ('xcone', y,z, x0,r0, x1,r1) — усечённый конус вдоль X
# Ориентация печати (FDM, без поддержек): back_shell — задней стенкой на стол; mid_frame — плитой на стол;
#   front_shell — лицом на стол; slider и кнопки — перевёрнуты (наружной стороной на стол).

P = dict(
    W=44.0, L=70.0, R_PCB=2.0,
    CLR=0.25,          # зазор плата-стенка
    WALL=2.0,          # боковая стенка
    T_BACK=1.4,        # задняя стенка (под антенной NFC — тонкая)
    T_FRONT=1.6,       # лицевая панель
    T_PCB=1.6,
    HF_GAP=0.6,        # стойки под HF
    COIL_T=2.5,        # катушка 125 кГц 28x28
    FERR_T=0.3,        # ферритовая плёнка NFC
    BATT=(25.0, 40.0, 8.0),   # 802540, стоит вертикально слева
    BATT_SWELL=0.3, GAP_CORE=0.2,
    ESP_H=3.11,        # высота модуля WROOM над core
    LCD_GAP=0.3,       # зазор экран - экран модуля ESP
    LCD_T=2.06,        # модуль экрана 1.69"
    LIP_H=1.2, LIP_W=1.0,
    INS_D=3.2, INS_L=3.5,      # латунные вставки M2 (термоустановка) под стяжные винты
    INS25_D=3.6, INS25_L=3.5,  # вставка M2.5 в ножке рамки (винт HF)
    M2_CLR=1.15, M25_CLR=1.4,
)

def zstack(p=P):
    z = {}
    z['hf_bot'] = p['T_BACK'] + p['HF_GAP']
    z['hf_top'] = z['hf_bot'] + p['T_PCB']
    z['coil_top'] = z['hf_top'] + p['COIL_T']
    z['ferr_top'] = z['coil_top'] + p['FERR_T']
    z['plate0'] = z['ferr_top'] + 0.2           # низ плиты рамки
    z['plate1'] = z['plate0'] + 1.0             # верх плиты
    z['batt_bot'] = z['ferr_top'] + 0.2          # аккумулятор на феррите (скотч)
    z['batt_top'] = z['batt_bot'] + p['BATT'][2]
    z['core_bot'] = z['batt_top'] + p['BATT_SWELL'] + p['GAP_CORE']
    z['core_top'] = z['core_bot'] + p['T_PCB']
    z['split'] = z['core_top']
    z['lcd_bot'] = z['core_top'] + p['ESP_H'] + p['LCD_GAP']
    z['lcd_top'] = z['lcd_bot'] + p['LCD_T']
    z['front_in'] = z['lcd_top'] + 0.04
    z['top'] = z['front_in'] + p['T_FRONT']
    z['lf_bot'] = z['plate1'] + 1.4             # низ платы LF (детали снизу висят над плитой)
    z['lf_top'] = z['lf_bot'] + p['T_PCB']
    return z

Z = zstack()

# ---------------------------------------------------------------- размещение (координаты core)
HF_OFF = (2.0, 3.0)                     # HF 40x64, петля NFC к верхнему краю
LF_OFF = (27.0, 9.0)                    # LF 17x20 справа, рядом со своими площадками J3 на core
HF_HOLES = [(5.18, 43.78), (38.78, 43.78)]     # M3 у HF; винты M2.5: левый — с гайкой, правый — во вставку ножки рамки
CORE_HOLES = {'H1': (24.4, 46.6), 'H2': (41.2, 2.8), 'H3': (16.6, 65.6)}   # стяжные винты M2 (сквозь core в рамку)
BATT_XY = (1.4, 3.6, 26.8, 44.0)        # гнездо аккумулятора (с зазором)
COIL_XY = (8.0, 8.4, 36.0, 36.4)
FERR_XY = (3.6, 4.6, 40.4, 40.1)
LCM = (1.5, 6.2, 31.57, 43.63)          # модуль экрана 30.07 x 37.43
LCD_AA = (2.549, 7.30, 30.521, 39.934)  # активная зона (чертёж: 1.049 слева, 1.1 сверху)
BUTTONS = [(36.7, 29.4), (36.7, 35.45), (36.7, 41.5), (36.7, 47.55)]
LEDS = [(21.6, 65.4), (24.8, 65.4)]
SLIDE_Y = 44.02                         # центр движка SW5 (PCM12, рычажок к левому краю)
USB_X = (4.2, 13.9)                     # корпус USB-C HRO TYPE-C-31-M-12 (8.94 мм)
J4_X = (19.8, 44.1)                     # гнездо Flipper 2x9 (торец)
SMA = (51.5, 8.8)                       # SMA в правой стенке: (y, z)
SD_SLOT = (32.4, 44.6)                  # щель microSD в правой стенке (y)
WIRE_L = (27.0, 40.6)                   # провода шлейфа HF (core J2 -> HF J1) вдоль левой стенки
WIRE_B = (49.3, 51.6)                   # провода аккумулятора к BT1 через левый край
WIRE_R = (18.0, 29.6)                   # провода шлейфа LF (core J3 -> LF J3) вдоль правой стенки
ANT_X = (3.4, 22.6)                     # выступ антенны WROOM за верхний край платы (0.65 мм)
EMU = (63.0, 10.0, 7.6)                 # «носик» эмуляции iButton на левой стенке: (y, z) центрального контакта, смещение бокового (GND) по Y
IBTN = (13.0, 55.0)                     # лунка iButton на лицевой панели (под экраном); боковой контакт — слева на 7.6

def rrect_off(d, z0, z1, p=P):
    return ('rrect', -d, -d, p['W'] + d, p['L'] + d, p['R_PCB'] + d, z0, z1)

def expand(prim):
    if prim[0] != 'rrect':
        return [prim]
    _, x0, y0, x1, y1, r, z0, z1 = prim
    out = [('box', x0 + r, y0, z0, x1 - r, y1, z1), ('box', x0, y0 + r, z0, x1, y1 - r, z1)]
    for cx in (x0 + r, x1 - r):
        for cy in (y0 + r, y1 - r):
            out.append(('cyl', 'z', cx, cy, r, z0, z1))
    return out

def B(x0, y0, z0, x1, y1, z1):
    return ('box', min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))

def C(x, y, r, z0, z1):
    return ('cyl', 'z', x, y, r, z0, z1)

def RR(x0, y0, x1, y1, r, z0, z1):
    return ('rrect', x0, y0, x1, y1, r, z0, z1)

# ---------------------------------------------------------------- задняя половина
def back_shell(p=P, z=Z):
    c = p['CLR']; w = p['WALL']; s = z['split']
    W, L = p['W'], p['L']
    xi0, xi1 = -c, W + c                         # внутренние грани стенок
    ops = [('add', rrect_off(c + w, 0.0, s)),
           ('add', rrect_off(c + p['LIP_W'], s, s + p['LIP_H'])),
           ('sub', rrect_off(c, p['T_BACK'], s + p['LIP_H'] + 0.1))]
    # стойки HF (кольца 0.6) + потай M2.5 снаружи
    for (x, y) in HF_HOLES:
        ops.append(('add', C(x, y, 3.0, p['T_BACK'] - 0.01, z['hf_bot'])))
    # опорные полоски под края HF (сверху и снизу платы)
    ops.append(('add', B(HF_OFF[0] + 3, HF_OFF[1] + 0.2, p['T_BACK'] - 0.01, HF_OFF[0] + 37, HF_OFF[1] + 1.6, z['hf_bot'])))
    ops.append(('add', B(HF_OFF[0] + 3, HF_OFF[1] + 62.4, p['T_BACK'] - 0.01, HF_OFF[0] + 37, HF_OFF[1] + 63.8, z['hf_bot'])))
    # опорные рёбра под плиту рамки (раньше были ножками рамки — висели под плитой при печати)
    p0 = z['plate0']
    for (xa, ya, xb, yb) in [(-c - 0.05, 6.0, 1.3, 42.0), (42.6, 6.0, W + c + 0.05, 46.0),
                             (42.6, 57.0, W + c + 0.05, 66.0), (-c - 0.05, 62.6, 1.3, 68.0)]:
        ops.append(('add', B(xa, ya, p['T_BACK'] - 0.01, xb, yb, p0)))
    for (x, y) in HF_HOLES:
        ops.append(('sub', C(x, y, p['M25_CLR'], -0.1, z['hf_bot'] + 0.1)))
        ops.append(('sub', ('cone', x, y, -0.01, 2.55, 1.15, 1.4)))
    # --- нижний торец: USB-C и гнездо Flipper
    cb = z['core_bot']
    uz0, uz1, r = cb - 3.6, cb + 0.2, 1.6
    ux0, ux1 = USB_X
    ops.append(('sub', B(ux0 + r, L - 0.5, uz0, ux1 - r, L + c + w + 0.5, uz1)))
    ops.append(('sub', B(ux0, L - 0.5, uz0 + r, ux1, L + c + w + 0.5, uz1 - r)))
    for xx in (ux0 + r, ux1 - r):
        for zz in (uz0 + r, uz1 - r):
            ops.append(('sub', ('cyl', 'y', xx, zz, r, L - 0.5, L + c + w + 0.5)))
    ops.append(('sub', B(J4_X[0], L - 0.5, cb - 5.5, J4_X[1], L + c + w + 0.5, s + p['LIP_H'] + 0.2)))
    # --- правая стенка: SMA, щель microSD, канал проводов LF
    ys, zs = SMA
    ops.append(('sub', ('cyl', 'x', ys, zs, 3.3, xi1 - 0.5, W + c + w + 0.5)))
    ops.append(('sub', B(xi1 - 0.1, ys - 4.6, zs - 4.6, xi1 + 0.6, ys + 4.6, zs + 4.6)))      # площадка под гайку
    ops.append(('sub', B(xi1 - 0.5, SD_SLOT[0], cb - 2.1, W + c + w + 0.5, SD_SLOT[1], cb + 0.1)))
    ops.append(('sub', ('cyl', 'z', W + c + w + 1.6, (SD_SLOT[0] + SD_SLOT[1]) / 2, 3.2, cb - 4.5, s + 0.1)))  # выемка под палец
    ops.append(('sub', B(xi1 - 0.5, WIRE_R[0], z['lf_bot'], xi1 + 1.0, WIRE_R[1], s + p['LIP_H'] + 0.2)))
    # --- левая стенка: каналы проводов HF и аккумулятора
    ops.append(('sub', B(xi0 - 1.0, WIRE_L[0], z['hf_top'], xi0 + 0.5, WIRE_L[1], s + p['LIP_H'] + 0.2)))
    ops.append(('sub', B(xi0 - 1.0, WIRE_B[0], cb - 4.0, xi0 + 0.5, WIRE_B[1], s + p['LIP_H'] + 0.2)))
    # движок выключателя: губа вырезана под пазом
    ops.append(('sub', B(xi0 - p['LIP_W'] - 0.1, SLIDE_Y - 3.2, s - 0.1, xi0 + 0.1, SLIDE_Y + 3.2, s + p['LIP_H'] + 0.2)))
    # --- верхний торец: выступ антенны WROOM (губа и стенка)
    ops.append(('sub', B(ANT_X[0], -c - 1.0, s - 0.6, ANT_X[1], -c + 0.1, s + p['LIP_H'] + 0.2)))
    # --- «носик» эмуляции iButton (левая стенка): бобышка Ø11 выступает на 2.5 мм, в центре контакт DATA,
    #     контакт GND — винт на стенке на 7.6 мм выше (по Y); касается края чашки считывателя
    ye, ze, dg = EMU; xo = -c - w
    ops.append(('add', ('xcone', ye, ze, xo + 0.01, 5.5, xo - 2.5, 3.0)))
    for yy in (ye, ye - dg):
        ops.append(('sub', ('cyl', 'x', yy, ze, 1.1, xo - 2.6, xi0 + 0.1)))
        ops.append(('sub', ('cyl', 'x', yy, ze, 2.4, xi0 - 0.8, xi0 + 0.1)))
    # гравировка зоны считывания NFC
    lx0, ly0 = HF_OFF[0] + 1.6, HF_OFF[1] + 1.6
    ops.append(('sub', B(lx0, ly0, -0.1, lx0 + 36.8, ly0 + 35.5, 0.3)))
    ops.append(('add', B(lx0 + 0.6, ly0 + 0.6, -0.01, lx0 + 36.2, ly0 + 34.9, 0.31)))
    return ops

# ---------------------------------------------------------------- средняя рамка
def mid_frame(p=P, z=Z):
    c = p['CLR']; p0, p1 = z['plate0'], z['plate1']; cb = z['core_bot']
    W, L = p['W'], p['L']
    ops = [('add', rrect_off(-0.05, p0, p1))]      # плита по контуру платы (чуть меньше)
    # окна и вырезы плиты
    ops.append(('sub', B(*BATT_XY[:2], p0 - 1, *BATT_XY[2:], p1 + 1)))             # аккумулятор лежит на феррите
    ops.append(('sub', B(W - 10.6, SMA[0] - 4.8, p0 - 1, W + 1, SMA[0] + 4.8, p1 + 1)))   # SMA
    ops.append(('sub', B(-1, 44.6, p0 - 1, 6.6, 62.2, p1 + 1)))                      # провода HF J1 + пайка
    ops.append(('sub', B(LF_OFF[0] + 0.6, LF_OFF[1] + 10.5, p0 - 1, LF_OFF[0] + 3.0, LF_OFF[1] + 15.0, p1 + 1)))   # катушка 125 кГц -> LF J1
    ops.append(('sub', B(LF_OFF[0] + 14.0, LF_OFF[1] + 13.0, p0 - 1, LF_OFF[0] + 16.6, LF_OFF[1] + 17.4, p1 + 1)))  # -> LF J2
    ops.append(('sub', B(30.0, 57.5, p0 - 1, 40.0, 62.6, p1 + 1)))                   # u.FL и пигтейл (доступ сверху)
    # (опорные рёбра под плиту — в задней половине; рамка печатается плитой на стол без поддержек)
    # правый винт HF: M2.5x12 потай снаружи -> крышка -> HF (гайка M2.5 на HF) -> плита -> вставка M2.5 в бобышке
    x, y = HF_HOLES[1]
    bt = p1 + 4.5
    ops.append(('add', C(x, y, 3.0, p0, bt)))
    ops.append(('sub', C(x, y, p['INS25_D'] / 2, bt - p['INS25_L'], bt + 0.1)))
    ops.append(('sub', C(x, y, p['M25_CLR'], p0 - 0.1, bt)))
    # бобышки под стяжные винты M2 (вставки сверху)
    for name, (x, y) in CORE_HOLES.items():
        rb = 2.5 if name == 'H2' else 2.2
        ops.append(('add', C(x, y, rb, p0, cb)))
        ops.append(('sub', C(x, y, p['INS_D'] / 2, cb - p['INS_L'], cb + 0.1)))
        ops.append(('sub', C(x, y, 0.9, p0 - 0.1, cb - p['INS_L'] + 0.1)))
    # гнездо платы LF: рёбра по краям (LF лежит на них, детали снизу висят), упоры по периметру
    lx, ly = LF_OFF
    for xx in (lx - 0.1, lx + 16.3):
        ops.append(('add', B(xx, ly + 0.5, p1 - 0.01, xx + 0.8, ly + 19.5, z['lf_bot'])))
    ops.append(('add', B(lx + 0.2, ly - 0.6, p1 - 0.01, lx + 17.25, ly - 0.15, z['lf_bot'] + 1.0)))   # слева упор — сам аккумулятор
    ops.append(('add', B(lx + 14.0, ly + 20.15, p1 - 0.01, lx + 17.25, ly + 20.6, z['lf_bot'] + 1.0)))
    # упор нижнего торца аккумулятора
    ops.append(('add', B(3.0, BATT_XY[3], p1 - 0.01, 20.0, BATT_XY[3] + 1.0, z['batt_bot'] + 4.0)))
    # колонны-упоры в низ core
    for (x, y) in [(9.0, 52.0), (19.5, 50.3), (30.5, 49.0), (31.0, 2.0)]:
        ops.append(('add', C(x, y, 1.8, p1 - 0.01, cb - 0.1)))
    return ops

# ---------------------------------------------------------------- передняя половина
def front_shell(p=P, z=Z):
    c = p['CLR']; w = p['WALL']; s = z['split']; fi = z['front_in']; top = z['top']
    W, L = p['W'], p['L']; xi0, xi1 = -c, W + c
    ops = [('add', rrect_off(c + w, s, top)),
           ('sub', rrect_off(c, s - 0.1, fi)),
           ('sub', rrect_off(c + p['LIP_W'] + 0.2, s - 0.1, s + p['LIP_H'] + 0.1))]
    # гнездо экрана: стенки вокруг модуля (экран вставляется изнутри, клеится к рамке окна)
    x0, y0, x1, y1 = LCM[0] - 0.15, LCM[1] - 0.15, LCM[2] + 0.15, LCM[3] + 0.15
    zl = z['lcd_bot'] + 0.3
    ops.append(('add', B(xi0 + 0.01, y0 - 0.8, zl, x1 + 0.8, y0, fi + 0.01)))       # верх
    ops.append(('add', B(xi0 + 0.01, y0, zl, x0, y1 + 0.8, fi + 0.01)))             # лево
    ops.append(('add', B(x1, y0 - 0.8, zl, x1 + 0.8, y1 + 0.8, fi + 0.01)))          # право
    ops.append(('add', B(x0 - 0.8, y1, zl, 12.6, y1 + 0.8, fi + 0.01)))              # низ (с проходом шлейфа 12.6..20.6)
    ops.append(('add', B(20.6, y1, zl, x1 + 0.8, y1 + 0.8, fi + 0.01)))
    # бобышки стяжных винтов
    for name, (x, y) in CORE_HOLES.items():
        ops.append(('add', C(x, y, 2.2, s, fi + 0.01)))
    # толкатели: направляющие втулки
    for (x, y) in BUTTONS:
        ops.append(('add', C(x, y, 2.95, fi - 0.6, fi + 0.01)))
    # световоды светодиодов (пруток 1.75)
    for (x, y) in LEDS:
        ops.append(('add', C(x, y, 1.55, z['core_top'] + 1.0, fi + 0.01)))
    # iButton: утолщение панели под лункой
    ops.append(('add', C(IBTN[0], IBTN[1], 9.4, fi - 1.0, fi + 0.01)))
    # --- вырезы
    # лунка iButton (Ø17, глубина 0.7) и 2 контакта-винта M2 (центр = DATA, сбоку = GND), гнёзда под гайки изнутри
    ops.append(('sub', C(IBTN[0], IBTN[1], 8.5, top - 0.7, top + 0.1)))
    for (x, y) in (IBTN, (IBTN[0] - 7.6, IBTN[1])):
        ops.append(('sub', C(x, y, 1.1, fi - 1.1, top + 0.1)))
        ops.append(('sub', C(x, y, 2.4, fi - 1.1, fi - 0.2)))
    for name, (x, y) in CORE_HOLES.items():
        ops.append(('sub', C(x, y, p['M2_CLR'], s - 0.1, top + 0.1)))
        ops.append(('sub', ('cone', x, y, top - 1.1, 1.15, top + 0.01, 2.05)))
    # окно экрана: активная зона + 0.3, скругление ~4; снаружи фаска-ступенька
    a = LCD_AA
    ops.append(('sub', RR(a[0] - 0.3, a[1] - 0.3, a[2] + 0.3, a[3] + 0.3, 3.6, fi - 0.1, top + 0.1)))
    ops.append(('sub', RR(a[0] - 0.9, a[1] - 0.9, a[2] + 0.9, a[3] + 0.9, 4.2, top - 0.5, top + 0.1)))
    for (x, y) in BUTTONS:
        ops.append(('sub', C(x, y, 2.5, fi - 0.7, top + 0.1)))
    for (x, y) in LEDS:
        ops.append(('sub', C(x, y, 0.95, z['core_top'] + 0.9, top + 0.1)))
    # движок выключателя: паз в левой стенке (открыт снизу)
    ops.append(('sub', B(-c - w - 0.5, SLIDE_Y - 2.95, s - 0.1, xi0 + 0.1, SLIDE_Y + 2.95, s + 1.8)))
    # выступ антенны WROOM за край платы — выборка во внутренней стенке
    ops.append(('sub', B(ANT_X[0], -c - 1.0, s - 0.1, ANT_X[1], -c + 0.1, s + 3.4)))
    # проход проводов через край платы (J2 HF, аккумулятор, J3 LF)
    ops.append(('sub', B(xi0 - 1.0, WIRE_L[0], s - 0.1, xi0 + 0.1, WIRE_L[1], s + 1.2)))
    ops.append(('sub', B(xi0 - 1.0, WIRE_B[0], s - 0.1, xi0 + 0.1, WIRE_B[1], s + 1.2)))
    ops.append(('sub', B(xi1 - 0.1, WIRE_R[0], s - 0.1, xi1 + 1.0, WIRE_R[1], s + 1.2)))
    return ops

# ---------------------------------------------------------------- толкатели и движок
def button_cap(x, y, z=Z):
    act = z['core_top'] + 1.54 + 0.05
    fi, top = z['front_in'], z['top']
    return [('add', C(x, y, 1.4, act, fi - 1.3)),
            ('add', C(x, y, 2.85, fi - 1.3, fi - 0.65)),
            ('add', C(x, y, 2.3, fi - 0.66, top + 0.6))]

def slider(y=SLIDE_Y, z=Z, p=P):
    s = z['split']; c = p['CLR']; w = p['WALL']
    return [('add', B(-c - w - 0.8, y - 3.8, s + 0.1, -c - w + 0.05, y + 3.8, s + 1.65)),     # ручка снаружи (шире паза)
            ('add', B(-c - w, y - 1.3, s + 0.1, -c + 0.02, y + 1.3, s + 1.65)),              # в пазу
            ('add', B(-c, y - 1.3, s + 0.3, 1.05, y - 0.72, s + 1.65)),                       # вилка на рычажок
            ('add', B(-c, y + 0.72, s + 0.3, 1.05, y + 1.3, s + 1.65)),
            ('add', B(-c, y - 3.2, s + 1.35, 1.05, y + 3.2, s + 1.65))]                       # перемычка над рычажком (держит изнутри)

def parts():
    d = {'back_shell': back_shell(), 'mid_frame': mid_frame(), 'front_shell': front_shell(), 'slider': slider()}
    for i, (x, y) in enumerate(BUTTONS):
        d['button_%d' % (i + 1)] = button_cap(x, y)
    return d

if __name__ == '__main__':
    for k, v in Z.items():
        print('%-10s %.2f' % (k, v))
    print('outer size: %.1f x %.1f x %.1f' % (P['W'] + 2 * (P['CLR'] + P['WALL']), P['L'] + 2 * (P['CLR'] + P['WALL']), Z['top']))
