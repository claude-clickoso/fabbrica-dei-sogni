# Monumenti principali stilizzati (facciate cartoon "pop-up" in vista 3/4, px sorgente)
import math
from village import hexc, shade, rect, rrect, WHITE, GOLD, LIGHTS, rng, fir, dome

TUFA = hexc('#EEC892'); TUFA_D = hexc('#D3A266'); TUFA_L = hexc('#FAE3B8'); TUFA_S = hexc('#B9854F')
DARK = hexc('#6B3E2A'); GLOW = hexc('#FFC85A'); GLOW_L = hexc('#FFE7A3'); RED = hexc('#C5383A')
TERRA = hexc('#D9774F'); WOOD = hexc('#7A4632'); GREEN = hexc('#2E6440')


def arch(x0, y0, x1, y1, n=10):
    """apertura ad arco a tutto sesto: rettangolo con semicerchio in alto"""
    r = (x1 - x0) / 2; cx = x0 + r
    pts = [(x0, y1), (x0, y0 + r)]
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        pts.append((cx + r * math.cos(a), y0 + r + r * math.sin(a)))
    pts += [(x1, y1)]
    return pts


def snow_strip(x0, x1, y, h=3.0):
    """neve su una cornice (bordo inferiore ondulato)"""
    w = x1 - x0; k = max(2, int(w / 9)); n = k * 5; ph = rng.uniform(0, 6)
    pts = [(x0 - 1, y - h * 0.4), (x1 + 1, y - h * 0.4)]
    for i in range(n + 1):
        t = 1 - i / n
        pts.append((x0 - 1 + (w + 2) * t, y + h * 0.6 + 1.1 * math.sin(ph + t * k * 2 * math.pi)))
    return ('poly', pts, WHITE)


def lit_window(P, x0, y0, x1, y1):
    P.append(('poly', arch(x0 - 1, y0 - 1, x1 + 1, y1 + 0.5), TUFA_S))
    P.append(('poly', arch(x0, y0, x1, y1), GLOW))
    P.append(('poly', arch(x0 + (x1 - x0) * 0.25, y0 + (x1 - x0) * 0.2, x1 - (x1 - x0) * 0.25, y1 - (y1 - y0) * 0.35), GLOW_L))


def lights_line(P, x0, x1, y, sag=3, step=5.5):
    n = max(2, int((x1 - x0) / 28)); seg = (x1 - x0) / n; k = 0
    for j in range(n):
        m = max(3, int(seg / step))
        for i in range(1, m):
            t = i / m; x = x0 + seg * (j + t); yy = y + sag * math.sin(math.pi * t)
            P.append(('circ', (x, yy), 1.3, LIGHTS[k % len(LIGHTS)])); k += 1


def shadow_box(S, x0, y0, x1, y1):
    S.shadows.append([(x0 + 2, y0 + 3), (x1 + 2, y0 + 3), (x1 + 9, y1 + 7), (x0 + 8, y1 + 7)])


# ---------------------------------------------------------------- Chiesa Madre (facciata sulla piazza)
def chiesa_madre(S):
    x0, x1, yb = 1950, 2190, 1428
    P = []
    # torri laterali
    for tx0 in (x0, x1 - 42):
        tx1 = tx0 + 42
        P.append(('poly', rect(tx0, yb - 98, tx1, yb), TUFA))
        P.append(('poly', rect(tx0, yb - 98, tx0 + 5, yb), TUFA_D))
        P.append(('poly', rect(tx0 - 2, yb - 62, tx1 + 2, yb - 57), TUFA_L))
        lit_window(P, tx0 + 13, yb - 52, tx1 - 13, yb - 28)
        P.append(('poly', rect(tx0 - 3, yb - 101, tx1 + 3, yb - 95), TUFA_L))
        lit_window(P, tx0 + 12, yb - 92, tx1 - 12, yb - 68)       # cella campanaria
        # cupolino
        cx = (tx0 + tx1) / 2; r = 17
        P.append(('poly', [(cx + r * math.cos(a), yb - 101 + r * 0.95 * math.sin(a))
                           for a in [math.pi + math.pi * i / 16 for i in range(17)]], TERRA))
        P.append(('poly', [(cx + r * 0.55 * math.cos(a), yb - 101 + r * 0.8 * math.sin(a))
                           for a in [math.pi + math.pi * i / 16 for i in range(17)]], WHITE))
        P.append(('poly', rect(cx - 2, yb - 128, cx + 2, yb - 116), TUFA_D))
        P.append(('circ', (cx, yb - 130), 3.2, GOLD))
        P.append(snow_strip(tx0 - 3, tx1 + 3, yb - 101))
    # ordine inferiore
    P.append(('poly', rect(x0 + 40, yb - 64, x1 - 40, yb), TUFA))
    for px in (x0 + 46, x0 + 72, x1 - 78, x1 - 52):
        P.append(('poly', rect(px, yb - 62, px + 6, yb), TUFA_L))
        P.append(('poly', rect(px + 4, yb - 62, px + 6, yb), TUFA_D))
    P.append(('poly', rect(x0 + 38, yb - 68, x1 - 38, yb - 62), TUFA_L))
    P.append(snow_strip(x0 + 38, x1 - 38, yb - 68))
    cx = (x0 + x1) / 2
    P.append(('poly', arch(cx - 17, yb - 50, cx + 17, yb), TUFA_S))
    P.append(('poly', arch(cx - 14, yb - 47, cx + 14, yb), WOOD))
    P.append(('circ', (cx, yb - 28), 7, GREEN)); P.append(('circ', (cx, yb - 28), 4, WOOD))     # ghirlanda
    P.append(('circ', (cx, yb - 22), 2, RED))
    for sx in (x0 + 59, x1 - 65):
        lit_window(P, sx - 6, yb - 40, sx + 12, yb - 12)
    # ordine superiore centrale + timpano
    P.append(('poly', rect(cx - 50, yb - 110, cx + 50, yb - 68), TUFA))
    for px in (cx - 48, cx - 26, cx + 20, cx + 42):
        P.append(('poly', rect(px, yb - 108, px + 6, yb - 68), TUFA_L))
    lit_window(P, cx - 13, yb - 104, cx + 13, yb - 74)
    P.append(('poly', [(cx - 50, yb - 68), (cx - 72, yb - 68), (cx - 50, yb - 92)], TUFA_D))   # volute
    P.append(('poly', [(cx + 50, yb - 68), (cx + 72, yb - 68), (cx + 50, yb - 92)], TUFA_D))
    P.append(('poly', [(cx - 58, yb - 110), (cx + 58, yb - 110), (cx, yb - 138)], TUFA_L))
    P.append(('poly', [(cx - 48, yb - 113), (cx + 48, yb - 113), (cx, yb - 134)], TUFA))
    P.append(('poly', [(cx - 58, yb - 110), (cx, yb - 138), (cx, yb - 132), (cx - 50, yb - 108)], WHITE))
    P.append(('poly', rect(cx - 1.6, yb - 152, cx + 1.6, yb - 136), GOLD))
    P.append(('poly', rect(cx - 6, yb - 148, cx + 6, yb - 145), GOLD))
    lights_line(P, x0 + 42, x1 - 42, yb - 62)
    shadow_box(S, x0, yb - 110, x1, yb)
    S.add(yb + 0.5, P)


# ---------------------------------------------------------------- Palazzo VII Aprile (loggia + torre orologio)
def palazzo_vii_aprile(S):
    x0, x1, yb = 2240, 2358, 1462
    P = []
    P.append(('poly', rect(x0, yb - 86, x1, yb), TUFA))
    n = 5; aw = (x1 - x0 - 8) / n
    for row, (ya, yz) in enumerate(((yb - 38, yb), (yb - 80, yb - 46))):
        for i in range(n):
            ax0 = x0 + 4 + i * aw + aw * 0.18; ax1 = ax0 + aw * 0.64
            P.append(('poly', arch(ax0 - 1.2, ya + 1, ax1 + 1.2, yz), TUFA_L))
            P.append(('poly', arch(ax0, ya + 3, ax1, yz), GLOW if row == 0 else hexc('#FFD77A')))
            P.append(('poly', arch(ax0 + 2.2, ya + 6, ax1 - 2.2, yz), GLOW_L if row == 1 else hexc('#FFDC8C')))
        P.append(('poly', rect(x0 - 2, ya - 6, x1 + 2, ya - 1.5), TUFA_L))
    for i in range(n + 1):
        px = x0 + 4 + i * aw - 1.5
        P.append(('poly', rect(px, yb - 80, px + 3, yb), TUFA_D))
    # balaustra in cima
    P.append(('poly', rect(x0 - 2, yb - 92, x1 + 2, yb - 86), TUFA_L))
    for i in range(int((x1 - x0) / 7)):
        P.append(('poly', rect(x0 + 2 + i * 7, yb - 91, x0 + 5 + i * 7, yb - 87), TUFA_D))
    P.append(snow_strip(x0 - 2, x1 + 2, yb - 92))
    lights_line(P, x0, x1, yb - 44, sag=4)
    # torre dell'orologio
    cx = (x0 + x1) / 2; tw = 15
    P.append(('poly', rect(cx - tw, yb - 150, cx + tw, yb - 86), TUFA))
    P.append(('poly', rect(cx - tw, yb - 150, cx - tw + 4, yb - 86), TUFA_D))
    P.append(('circ', (cx, yb - 112), 10.5, TUFA_L)); P.append(('circ', (cx, yb - 112), 8.5, WHITE))
    P.append(('poly', rect(cx - 0.9, yb - 119, cx + 0.9, yb - 112), DARK))
    P.append(('poly', rect(cx, yb - 112.9, cx + 6, yb - 111.1), DARK))
    P.append(('poly', rect(cx - tw - 3, yb - 132, cx + tw + 3, yb - 127), TUFA_L))
    P.append(snow_strip(cx - tw - 3, cx + tw + 3, yb - 132, 2.5))
    P.append(('poly', rect(cx - tw + 3, yb - 160, cx + tw - 3, yb - 132), TUFA))
    lit_window(P, cx - 6, yb - 157, cx + 6, yb - 136)
    P.append(('poly', rect(cx - tw, yb - 165, cx + tw, yb - 160), TUFA_L))
    P.append(snow_strip(cx - tw, cx + tw, yb - 165, 2.5))
    P.append(('poly', [(cx - 7, yb - 165), (cx + 7, yb - 165), (cx, yb - 182)], TUFA_D))
    P.append(('circ', (cx, yb - 184), 3, GOLD))
    shadow_box(S, x0, yb - 92, x1, yb)
    S.add(yb + 0.5, P)


# ---------------------------------------------------------------- San Pietro: facciata su Via XI Maggio + torre belvedere
def san_pietro(S):
    x0, x1, yb = 1405, 1812, 1262
    P = [('poly', rect(x0, yb - 40, x1, yb), TUFA), ('poly', rect(x0 - 1, yb - 44, x1 + 1, yb - 40), TUFA_L)]
    P.append(snow_strip(x0 - 1, x1 + 1, yb - 44))
    for i in range(12):
        wx = x0 + 22 + i * 31
        if 1545 < wx < 1585 or wx > 1740:
            continue
        lit_window(P, wx, yb - 34, wx + 9, yb - 20)
    # portali ogivali
    for px in (1565, 1470):
        P.append(('poly', [(px - 13, yb), (px - 13, yb - 20), (px, yb - 36), (px + 13, yb - 20), (px + 13, yb)], TUFA_S))
        P.append(('poly', [(px - 10, yb), (px - 10, yb - 19), (px, yb - 32), (px + 10, yb - 19), (px + 10, yb)], WOOD))
    P.append(('circ', (1565, yb - 18), 5.5, GREEN)); P.append(('circ', (1565, yb - 18), 3, WOOD))
    lights_line(P, x0, x1 - 60, yb - 38, sag=3)
    shadow_box(S, x0, yb - 44, x1, yb)
    S.add(yb + 0.4, P)
    # torre belvedere (specola) a doppio loggiato con cuspide
    S0 = S; S = Scaled(S0, 1784, yb, 1.4)
    tx0, tx1 = 1756, 1812; T = []
    T.append(('poly', rect(tx0, yb - 150, tx1, yb), TUFA))
    T.append(('poly', rect(tx0, yb - 150, tx0 + 6, yb), TUFA_D))
    for lv, (ya, yz) in enumerate(((yb - 92, yb - 62), (yb - 140, yb - 104))):
        for i in range(3):
            ax0 = tx0 + 6 + i * 15.5; lit_window(T, ax0, ya, ax0 + 10.5, yz)
        T.append(('poly', rect(tx0 - 2, ya - 8, tx1 + 2, ya - 4), TUFA_L))
        T.append(snow_strip(tx0 - 2, tx1 + 2, ya - 8, 2.5))
    T.append(('poly', rect(tx0 - 3, yb - 156, tx1 + 3, yb - 150), TUFA_L))
    cx = (tx0 + tx1) / 2
    T.append(('poly', [(tx0 - 3, yb - 156), (tx1 + 3, yb - 156), (cx, yb - 205)], RED))
    T.append(('poly', [(cx, yb - 156), (tx1 + 3, yb - 156), (cx, yb - 205)], shade(RED, 0.8)))
    T.append(('poly', [(cx - 9, yb - 182), (cx + 9, yb - 182), (cx, yb - 205)], WHITE))
    for i in range(4):
        T.append(('poly', [(tx0 + 2 + i * 14, yb - 157), (tx0 + 9 + i * 14, yb - 157), (tx0 + 5.5 + i * 14, yb - 162)], WHITE))
    T.append(('circ', (cx, yb - 208), 3.5, GOLD))
    shadow_box(S, tx0, yb - 160, tx1, yb)
    S.add(yb + 1, T)


# ---------------------------------------------------------------- San Giovannello (chiesetta) e Palazzo Spano'
def san_giovannello(S):
    x0, x1, yb = 1308, 1395, 840
    cx = (x0 + x1) / 2; P = []
    P.append(('poly', [(x0, yb), (x0, yb - 58), (cx, yb - 90), (x1, yb - 58), (x1, yb)], TUFA))
    P.append(('poly', [(x0 - 3, yb - 56), (cx, yb - 93), (cx, yb - 87), (x0 + 3, yb - 58)], WHITE))
    P.append(('poly', [(x1 + 3, yb - 56), (cx, yb - 93), (cx, yb - 87), (x1 - 3, yb - 58)], hexc('#EAF1FA')))
    P.append(('circ', (cx, yb - 62), 9, TUFA_S)); P.append(('circ', (cx, yb - 62), 7, GLOW))
    for a in range(8):
        aa = a * math.pi / 4
        P.append(('poly', [(cx, yb - 62), (cx + 7 * math.cos(aa), yb - 62 + 7 * math.sin(aa)),
                           (cx + 7 * math.cos(aa + 0.2), yb - 62 + 7 * math.sin(aa + 0.2))], GLOW_L))
    P.append(('poly', arch(cx - 13, yb - 42, cx + 13, yb), TUFA_S))
    P.append(('poly', arch(cx - 10, yb - 39, cx + 10, yb), WOOD))
    P.append(('circ', (cx, yb - 24), 5.5, GREEN)); P.append(('circ', (cx, yb - 24), 3, WOOD))
    # campanile a vela
    P.append(('poly', rect(cx - 9, yb - 110, cx + 9, yb - 88), TUFA))
    P.append(('poly', arch(cx - 5, yb - 107, cx + 5, yb - 92), DARK))
    P.append(('circ', (cx, yb - 96), 3, GOLD))
    P.append(snow_strip(cx - 10, cx + 10, yb - 110, 2.5))
    lights_line(P, x0 + 4, x1 - 4, yb - 46, sag=3)
    shadow_box(S, x0, yb - 90, x1, yb)
    S.add(yb + 0.5, P)


def palazzo_spano(S):
    x0, x1, yb = 518, 598, 1238
    P = [('poly', rect(x0, yb - 82, x1, yb), hexc('#F3D1B4')), ('poly', rect(x0, yb - 82, x0 + 4, yb), hexc('#DDB08C'))]
    for fl, yy in enumerate((yb - 74, yb - 50)):
        for i in range(4):
            wx = x0 + 8 + i * 18
            lit_window(P, wx, yy, wx + 9, yy + 17)
            P.append(('poly', rect(wx - 3, yy + 17, wx + 12, yy + 19.5), DARK))         # balconcino
        P.append(('poly', rect(x0 - 1, yy - 5, x1 + 1, yy - 2.5), hexc('#FBE3CC')))
    P.append(('poly', arch(x0 + 30, yb - 28, x0 + 50, yb), TUFA_S))
    P.append(('poly', arch(x0 + 32.5, yb - 25.5, x0 + 47.5, yb), WOOD))
    lit_window(P, x0 + 9, yb - 24, x0 + 18, yb - 8); lit_window(P, x1 - 18, yb - 24, x1 - 9, yb - 8)
    P.append(('poly', rect(x0 - 2, yb - 88, x1 + 2, yb - 82), hexc('#FBE3CC')))
    P.append(snow_strip(x0 - 2, x1 + 2, yb - 88))
    lights_line(P, x0, x1, yb - 30, sag=3)
    shadow_box(S, x0, yb - 88, x1, yb)
    S.add(yb + 0.5, P)


class Scaled:
    """proxy di Scene che ingrandisce i primitivi attorno a un punto (cx, yb)"""
    def __init__(self, S, cx, yb, k):
        self.S, self.cx, self.yb, self.k = S, cx, yb, k

    def T(self, p):
        return (self.cx + (p[0] - self.cx) * self.k, self.yb + (p[1] - self.yb) * self.k)

    @property
    def shadows(self):
        me = self
        class L(list):
            def append(self_, poly):
                me.S.shadows.append([me.T(q) for q in poly])
        return L()

    def add(self, z, prims):
        out = []
        for p in prims:
            if p[0] == 'poly':
                out.append(('poly', [self.T(q) for q in p[1]], p[2]))
            else:
                out.append(('circ', self.T(p[1]), p[2] * self.k, p[3]))
        self.S.add(z, out)


SCALE = {'duomo': ((2070, 1428), 1.15), 'vii': ((2299, 1462), 1.5), 'sp': ((1784, 1262), 1.0),
         'giov': ((1351, 840), 1.55), 'spano': ((558, 1238), 1.6)}


def add_all(S):
    chiesa_madre(Scaled(S, *SCALE['duomo'][0], SCALE['duomo'][1]))
    palazzo_vii_aprile(Scaled(S, *SCALE['vii'][0], SCALE['vii'][1]))
    san_pietro(S)
    san_giovannello(Scaled(S, *SCALE['giov'][0], SCALE['giov'][1]))
    palazzo_spano(Scaled(S, *SCALE['spano'][0], SCALE['spano'][1]))
