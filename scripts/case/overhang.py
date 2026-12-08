# Анализ печатаемости FDM: вокселизация каждой детали в ориентации печати, поиск нависаний и мостов.
# Правило: вокcель слоя k опирается, если под ним (слой k-1) есть материал в пределах 1 вокселя (≈45° при dz = dxy).
# Неопёртые области: «мелкие» (вылет <= 0.6 мм) — норма; «мост» — держится минимум за 2 разные опоры и
# пролёт <= 2*MAXD; остальное — консоль (нужна поддержка или переделка).
import numpy as np, sys
from scipy import ndimage
from check3 import voxelize, prim_bbox
from case_gen3 import parts, expand, Z, P

RES = 0.2
OK_D = 0.6          # допустимый вылет консоли, мм
BRIDGE_D = 10.0     # полупролёт моста, мм (пролёт до 20 мм — H2S тянет уверенно)

# ориентация печати: 'up' — как в сборке (низ по Z на столе), 'flip' — перевёрнута
ORIENT = {'back_shell': 'up', 'mid_frame': 'up', 'front_shell': 'flip', 'slider': 'flip'}

def part_bbox(ops):
    lo = np.array([1e9] * 3); hi = -lo
    for op, prim in ops:
        if op != 'add': continue
        for pr in expand(prim):
            a, b = prim_bbox(pr); lo = np.minimum(lo, a); hi = np.maximum(hi, b)
    return lo - 0.4, hi + 0.4

def analyze(name, ops, orient, verbose=True):
    lo, hi = part_bbox(ops)
    G, (xs, ys, zs) = voxelize(ops, RES, tuple(lo), tuple(hi))
    if orient == 'flip':
        G = G[:, :, ::-1]; zs_b = zs[::-1]
    else:
        zs_b = zs
    nz = G.shape[2]
    k0 = int(np.argmax(G.reshape(-1, nz).any(0)))
    st = ndimage.generate_binary_structure(2, 2)
    flag = np.zeros_like(G, dtype=np.uint8)   # 1 = мост, 2 = консоль
    stats = []
    for k in range(k0 + 1, nz):
        L = G[:, :, k]
        if not L.any(): continue
        sup = L & ndimage.binary_dilation(G[:, :, k - 1], st)
        U = L & ~sup
        if not U.any(): continue
        # геодезическое расстояние внутри слоя от опёртого материала
        d = ndimage.distance_transform_edt(~sup) * RES
        lab, n = ndimage.label(U, st)
        for i in range(1, n + 1):
            m = lab == i
            md = d[m].max()
            if md <= OK_D: continue
            ring = ndimage.binary_dilation(m, st) & sup
            na = ndimage.label(ring, st)[1]
            border = ndimage.binary_dilation(m, st) & ~m
            closed = (border & sup).sum() >= 0.7 * border.sum()      # мост, замкнутый по контуру (дно лунки и т.п.)
            kind = 1 if ((na >= 2 or closed) and md <= BRIDGE_D) else 2
            flag[:, :, k][m] = kind
    out = []
    for kind in (1, 2):
        lab, n = ndimage.label(flag == kind, np.ones((3, 3, 3)))
        for i in range(1, n + 1):
            I, J, K = np.nonzero(lab == i)
            if len(I) < 4: continue
            zp = (K.min() - k0) * RES
            area = len(I) * RES * RES
            kd = 'мост' if kind == 1 else ('мелочь' if area < 2.0 else 'КОНСОЛЬ')
            out.append(dict(kind=kd, n=len(I), area=len(I) * RES * RES,
                            x=(xs[I.min()], xs[I.max()]), y=(ys[J.min()], ys[J.max()]),
                            z=(zs_b[K].min(), zs_b[K].max()), zprint=zp))
    out.sort(key=lambda r: (r['kind'] != 'КОНСОЛЬ', -r['area']))
    if verbose:
        nb = sum(1 for r in out if r['kind'] == 'мост'); nc = sum(1 for r in out if r['kind'] == 'КОНСОЛЬ')
        print('== %s (%s): консолей (нужна поддержка) %d, мостов %d, высота печати %.1f мм' % (name, orient, nc, nb, (nz - k0) * RES))
        for r in out:
            print('  %-8s %6.1f мм² x %5.1f..%5.1f y %5.1f..%5.1f z(сборка) %5.1f..%5.1f  h_печати %.1f'
                  % (r['kind'], r['area'], *r['x'], *r['y'], *r['z'], r['zprint']))
    return out

if __name__ == '__main__':
    pr = parts()
    sel = sys.argv[1:] or ['back_shell', 'mid_frame', 'front_shell', 'slider', 'button_1']
    for nm in sel:
        analyze(nm, pr[nm], ORIENT.get(nm, 'flip'))
