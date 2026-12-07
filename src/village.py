# Villaggio di Natale cartoon generato sulla pianta reale (strade tracciate + isolati)
# Geometria in pixel sorgente (4032x3024). Primitivi: ('poly', pts, rgb) / ('circ', c, r, rgb)
import numpy as np, cv2, math
from stylize import CX0, CY0, CX1, CY1, disk
import streets


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def shade(c, k):
    return tuple(max(0, min(1, v * k)) for v in c)


def mix(c, d, t):
    return tuple(a * (1 - t) + b * t for a, b in zip(c, d))


SNOW = hexc('#F5F8FD'); SNOW_B = hexc('#DCE6F3'); WHITE = (1, 1, 1)
PAVE = hexc('#EADCD2'); PAVE_EDGE = hexc('#D5C2B4'); SHADOW = hexc('#8796B8')
WALLS = [hexc(c) for c in ('#F6C9C4', '#FBE6C6', '#FFF1DA', '#F9D4AE', '#FBE6C6', '#CFE1F3', '#F3B9B2', '#FFF1DA')]
ROOFS = [hexc(c) for c in ('#C5383A', '#D9534F', '#D9774F', '#2E6440', '#4A7DB0', '#B4463E', '#E08A5A')]
ROOF_W = np.array([0.26, 0.16, 0.2, 0.1, 0.06, 0.12, 0.1])
WIN = hexc('#FFD45E'); WIN_F = hexc('#7A4A36'); DOOR = hexc('#8C4A32')
LIGHTS = [hexc(c) for c in ('#F5C542', '#E4108F', '#3A78E0', '#F0612F', '#37C49A', '#FFFFFF')]
FIR_D = hexc('#2E6440'); FIR = hexc('#3F8A55'); FIR_L = hexc('#5FAE6A'); GOLD = hexc('#F5C542')

rng = np.random.default_rng(11)
X0, Y0, X1, Y1 = CX0 - 40, CY0 - 40, CX1 + 40, CY1 + 40     # area generata (un po' oltre il ritaglio)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, r, n=5):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def wavy_band(x0, x1, ya, yb, top=True):
    """fascia di neve tra ya e yb; il bordo libero (ya se top, yb altrimenti) e' ondulato"""
    w = x1 - x0; k = max(2, int(w / 10)); n = k * 6; amp = min(1.8, (yb - ya) * 0.35)
    ph = rng.uniform(0, 6.28)
    wav = [(x0 + w * i / n, (ya if top else yb) + (1 if top else -1) * 0 + amp * math.sin(ph + i / n * k * 2 * math.pi))
           for i in range(n + 1)]
    if top:
        return wav + [(x1, yb + 0.3), (x0, yb + 0.3)]
    return [(x0, ya - 0.3), (x1, ya - 0.3)] + wav[::-1]


def vwavy(xa, xb, y0, y1, left=True):
    """fascia verticale di neve, bordo libero ondulato"""
    h = y1 - y0; k = max(2, int(h / 10)); n = k * 6; amp = min(1.8, (xb - xa) * 0.35); ph = rng.uniform(0, 6.28)
    wav = [((xa if left else xb) + amp * math.sin(ph + i / n * k * 2 * math.pi), y0 + h * i / n) for i in range(n + 1)]
    if left:
        return wav + [(xb + 0.3, y1), (xb + 0.3, y0)]
    return [(xa - 0.3, y0), (xa - 0.3, y1)] + wav[::-1]


def snow_cap(x0, y0, x1, y1, depth, waves=None):
    """neve sul tetto: copre dall'alto fino a 'depth' con bordo ondulato"""
    w = x1 - x0; waves = waves or max(2, int(w / 9))
    pts = [(x0 - 0.6, y0 - 0.6), (x1 + 0.6, y0 - 0.6)]
    n = waves * 6
    for i in range(n + 1):
        t = 1 - i / n; x = x0 + w * t
        y = y0 + depth + 1.6 * math.sin(t * waves * 2 * math.pi) * (0.6 + 0.4 * math.sin(t * 7.3))
        pts.append((x + (0.6 if i == 0 else -0.6 if i == n else 0), y))
    return pts


# ----------------------------------------------------------------- oggetti
class Scene:
    def __init__(self):
        self.shadows = []     # poligoni ombra (stesso colore, trasparenza unica)
        self.items = []       # (zorder, [primitivi])
        self.houses = []      # per il 3D
        self.firs = []

    def add(self, z, prims):
        self.items.append((z, prims))


def house(S, x, y, w, d, hw, wall=None, roof=None, lights=None, snow=True, chimney=None):
    wall = wall or WALLS[rng.integers(len(WALLS))]
    roof = roof or ROOFS[rng.choice(len(ROOFS), p=ROOF_W)]
    S.houses.append(dict(x=x, y=y, w=w, d=d + hw, wall=wall, roof=roof, lights=bool(lights), chimney=chimney, axis='h'))
    P = []
    # muro frontale (lato sud) con finestre illuminate e porta
    P.append(('poly', rect(x, y + d, x + w, y + d + hw), wall))
    P.append(('poly', rect(x, y + d, x + w, y + d + 1.2), shade(wall, 0.82)))
    nwin = max(1, int((w - 5) // 11))
    sp = w / (nwin + 1)
    door_i = rng.integers(nwin) if w > 18 else -1
    for i in range(nwin):
        cx = x + sp * (i + 1)
        if i == door_i:
            P.append(('poly', rrect(cx - 2.8, y + d + hw * 0.32, cx + 2.8, y + d + hw + 0.01, 1.6, 3), DOOR))
        else:
            P.append(('poly', rrect(cx - 2.6, y + d + hw * 0.26, cx + 2.6, y + d + hw * 0.7, 1.0, 2), WIN))
    # tetto a due falde: falda nord (in alto) piu' scura, falda sud piena; neve a cavallo del colmo
    rid = y + d * 0.40
    P.append(('poly', rect(x - 1.2, y, x + w + 1.2, rid), shade(roof, 0.74)))
    P.append(('poly', rect(x - 1.2, rid, x + w + 1.2, y + d + 1.0), roof))
    P.append(('poly', rect(x - 1.2, y + d - 0.4, x + w + 1.2, y + d + 1.0), shade(roof, 0.8)))
    if chimney:
        cx = x + w * chimney
        P.append(('poly', rect(cx - 2.6, y + d * 0.08, cx + 2.6, y + d * 0.36), shade(wall, 0.85)))
        P.append(('poly', rect(cx - 3.0, y + d * 0.04, cx + 3.0, y + d * 0.12), WHITE))
    if snow:
        a = (rid - y) * rng.uniform(0.45, 0.7); b = (y + d - rid) * rng.uniform(0.3, 0.55)
        P.append(('poly', wavy_band(x - 1.2, x + w + 1.2, rid - a, rid, top=True), SNOW_B))
        P.append(('poly', wavy_band(x - 1.2, x + w + 1.2, rid, rid + b, top=False), WHITE))
    if lights:   # lucine sotto la gronda
        n = max(3, int(w / 5.0))
        for i in range(n):
            t = (i + 0.5) / n; xx = x + w * t; yy = y + d + 1.6 + 0.9 * math.sin(t * math.pi * 2 * max(1, w // 14))
            P.append(('circ', (xx, yy), 1.25, LIGHTS[(i + int(x)) % len(LIGHTS)]))
    S.shadows.append([(x + 1, y + 2), (x + w + 1, y + 2), (x + w + 7, y + d + hw + 5), (x + 6, y + d + hw + 5)])
    S.add(y + d + hw, P)


def fir(S, cx, cy, r, lights=True, star=False):
    S.firs.append((cx, cy, r, bool(lights), bool(star)))
    P = []; k = 8
    for lay, (rr, col) in enumerate(((r, FIR_D), (r * 0.74, FIR), (r * 0.46, FIR_L))):
        pts = []
        a0 = rng.uniform(0, 1) + lay * 0.4
        for i in range(2 * k):
            a = a0 + i * math.pi / k; q = rr if i % 2 == 0 else rr * 0.7
            pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
        P.append(('poly', pts, col))
    for i in range(5):   # neve sulle punte in alto a sinistra
        a = math.radians(200 + i * 22); P.append(('circ', (cx + r * 0.72 * math.cos(a), cy + r * 0.72 * math.sin(a)),
                                                  r * 0.16, WHITE))
    if lights:
        for j in range(7):
            a = rng.uniform(0, 6.28); q = rng.uniform(0.2, 0.75) * r
            P.append(('circ', (cx + q * math.cos(a), cy + q * math.sin(a)), max(0.9, r * 0.085), LIGHTS[j % 6]))
    P.append(('circ', (cx, cy), r * (0.2 if star else 0.12), GOLD))
    S.shadows.append([(cx + 3 + r * math.cos(a), cy + 5 + r * math.sin(a)) for a in np.linspace(0, 6.28, 20)])
    S.add(cy + r * 0.6, P)


def wing(S, x0, y0, x1, y1, hw, roof, wall, axis='h', lights=False):
    """corpo di fabbrica lungo (chiostri/palazzi)"""
    if axis == 'h':
        house(S, x0, y0, x1 - x0, y1 - y0, hw, wall=wall, roof=roof, lights=lights)
    else:   # colmo verticale: falde est/ovest
        S.houses.append(dict(x=x0, y=y0, w=x1 - x0, d=y1 - y0 + hw, wall=wall, roof=roof, lights=False, chimney=None, axis='v'))
        P = [('poly', rect(x0, y1, x1, y1 + hw), wall)]
        mid = (x0 + x1) / 2
        P.append(('poly', rect(x0, y0, mid, y1 + 0.5), shade(roof, 0.8)))
        P.append(('poly', rect(mid, y0, x1, y1 + 0.5), roof))
        sw_ = (x1 - x0) * 0.16
        P.append(('poly', vwavy(mid - sw_, mid, y0 + 2, y1 - 2, left=True), SNOW_B))
        P.append(('poly', vwavy(mid, mid + sw_ * 1.2, y0 + 2, y1 - 2, left=False), WHITE))
        S.shadows.append([(x0 + 1, y0 + 2), (x1 + 6, y0 + 4), (x1 + 6, y1 + hw + 5), (x0 + 5, y1 + hw + 5)])
        S.add(y1 + hw, P)


def cloister(S, x0, y0, x1, y1, t, roof, wall, tree=True, court=None):
    hw = 10
    wing(S, x0, y0, x1, y0 + t, hw, roof, wall)
    wing(S, x0, y0 + t + hw, x0 + t, y1 - t, hw, roof, wall, axis='v')
    wing(S, x1 - t, y0 + t + hw, x1, y1 - t, hw, roof, wall, axis='v')
    wing(S, x0, y1 - t, x1, y1 - hw, hw, roof, wall, lights=True)
    if tree:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 6
        fir(S, cx, cy, min(x1 - x0, y1 - y0) * 0.14, star=True)


def dome(S, cx, cy, r, col=hexc('#9DB9DA')):
    P = [('circ', (cx, cy), r + 2, shade(col, 0.7)), ('circ', (cx, cy), r, col)]
    for i in range(8):
        a = i * math.pi / 4
        P.append(('poly', [(cx + 0.3 * r * math.cos(a), cy + 0.3 * r * math.sin(a)),
                           (cx + r * math.cos(a), cy + r * math.sin(a)),
                           (cx + r * math.cos(a + 0.09), cy + r * math.sin(a + 0.09))], shade(col, 0.82)))
    P.append(('circ', (cx - r * 0.25, cy - r * 0.25), r * 0.45, WHITE))
    P.append(('circ', (cx, cy), r * 0.22, GOLD))
    S.shadows.append([(cx + 6 + (r + 2) * math.cos(a), cy + 7 + (r + 2) * math.sin(a)) for a in np.linspace(0, 6.28, 28)])
    S.add(cy + r + 1e5, P)


# ----------------------------------------------------------------- zone speciali (px sorgente)
SPECIAL = {
    'cloister_big': (632, 505, 1040, 935),
    'sanpietro': (1405, 885, 1812, 1262),
    'duomo': (1945, 1418, 2195, 1945),
    'chiesa_w': (1828, 1292, 1924, 1478),
    'salinia': (2205, 1292, 2395, 1476),
    'regali': (1280, 700, 1422, 852),
    'note': (488, 1100, 628, 1250),
    'garden_n': (1848, 225, 2040, 500),
    'garden_duomo': (1880, 1478, 1945, 1720),
    'park_s': (780, 1795, 905, 1890),
    'parking': (808, 925, 1034, 998),
}


def street_mask(margin=0):
    w, h = X1 - X0, Y1 - Y0
    st = np.zeros((h, w), np.uint8)
    for pts, sw in streets.STREETS:
        cv2.polylines(st, [np.array([(x - X0, y - Y0) for x, y in pts], np.int32)], False, 255, int(sw + 2 * margin))
    for pl in streets.PLAZAS:
        cv2.fillPoly(st, [np.array([(x - X0, y - Y0) for x, y in pl], np.int32)], 255)
    return st


def build():
    import island
    S = Scene()
    # area libera per le case: dentro l'isola (meno la cintura di bosco), fuori da strade e zone speciali
    free = (street_mask(margin=3) == 0).astype(np.uint8)
    free &= island.mask_src(X0, Y0, X1 - X0, Y1 - Y0, erode_cm=3.0)
    for k, (a, b, c, d) in SPECIAL.items():
        free[b - Y0 - 4:d - Y0 + 4, a - X0 - 4:c - X0 + 4] = 0
    occ = np.zeros_like(free)
    # schiera di case a file, dal basso verso l'alto non importa: z-order a parte
    y = Y0 + 2
    while y < Y1 - 30:
        dmax = rng.uniform(30, 44); hw = rng.uniform(11, 14); rowh = dmax + hw
        x = X0 + rng.uniform(0, 14)
        while x < X1 - 20:
            w = rng.uniform(30, 62) if rng.random() > 0.12 else rng.uniform(70, 100)
            d = dmax * rng.uniform(0.72, 1.0)
            xi0, yi0, xi1, yi1 = int(x - X0), int(y - Y0), int(x + w - X0), int(y + rowh - Y0)
            if xi1 >= free.shape[1] or yi1 >= free.shape[0]:
                break
            yt = y + (dmax - d)
            reg = free[int(yt - Y0):yi1 + 1, xi0:xi1 + 1]
            if reg.size and reg.min() > 0 and occ[yi0:yi1 + 1, xi0:xi1 + 1].max() == 0:
                if rng.random() < 0.24:   # cortiletto innevato con abete
                    fir(S, x + w / 2, y + rowh / 2, min(w, rowh) * 0.4, lights=True)
                else:
                    house(S, x, yt, w, d, hw, lights=rng.random() < 0.35,
                          chimney=rng.uniform(0.2, 0.8) if rng.random() < 0.4 else None)
                occ[yi0:yi1 + 1, xi0:xi1 + 1] = 1
                x += w + rng.choice([0.0, 0.0, 2.0, 4.0])
            else:
                ok = False
                for w2 in (22, 16):
                    xi1 = int(x + w2 - X0)
                    reg = free[int(yt - Y0):yi1 + 1, xi0:xi1 + 1]
                    if reg.size and reg.min() > 0 and occ[yi0:yi1 + 1, xi0:xi1 + 1].max() == 0:
                        house(S, x, yt, w2, d, hw); occ[yi0:yi1 + 1, xi0:xi1 + 1] = 1; x += w2 + 1; ok = True; break
                if not ok:
                    x += 5
        y += rowh + rng.uniform(2.0, 6.0)

    TERRA = hexc('#D9774F'); CREAMW = hexc('#FBE6C6'); PINKW = hexc('#F6C9C4')
    # chiostro grande e San Pietro
    cloister(S, 632, 505, 1040, 925, 62, TERRA, CREAMW, tree=False)
    cloister(S, 1405, 885, 1812, 1255, 56, hexc("#C5383A"), PINKW, tree=False)
    # Duomo: navata (colmo N-S) + cupola + facciata
    wing(S, 1960, 1428, 2180, 1755, 12, hexc('#B4463E'), hexc('#FFF1DA'), axis='v')
    wing(S, 1950, 1745, 2190, 1880, 12, hexc('#B4463E'), hexc('#FFF1DA'))
    dome(S, 2072, 1800, 52)
    dome(S, 1990, 1790, 20); dome(S, 2150, 1790, 20)
    # chiesa a ovest della piazza
    wing(S, 1832, 1296, 1920, 1430, 10, hexc('#D9774F'), hexc('#F9D4AE'), axis='v')
    dome(S, 1876, 1428, 24, hexc('#F3B9B2'))
    # monumenti principali stilizzati
    import monuments
    monuments.add_all(S)
    # giardini con abeti
    for (a, b, c, d), dens in ((SPECIAL['garden_n'], 34), (SPECIAL['garden_duomo'], 26), (SPECIAL['park_s'], 28)):
        S.add(b, [('poly', rrect(a, b, c, d, 10), hexc('#E9F2EC'))])
        yy = b + dens * 0.6
        while yy < d - 6:
            xx = a + dens * 0.6 + (dens * 0.5 if int((yy - b) / dens) % 2 else 0)
            while xx < c - 6:
                fir(S, xx + rng.uniform(-4, 4), yy + rng.uniform(-4, 4), rng.uniform(12, 16))
                xx += dens
            yy += dens * 0.85
    # parcheggio sotto il chiostro: piazzetta con albero
    fir(S, 921, 962, 20, star=True)
    # albero di Natale all'incrocio davanti al Palazzo
    fir(S, 2212, 1300, 22, star=True)
    return S


# ----------------------------------------------------------------- render raster (anteprima)
def render_raster(S, f=1.0, out=None, pave=True):
    w, h = int(round((CX1 - CX0) * f)), int(round((CY1 - CY0) * f))
    img = np.ones((h, w, 3), np.float32) * np.array(SNOW, np.float32)
    def P(pts):
        return np.array([((x - CX0) * f * 16, (y - CY0) * f * 16) for x, y in pts], np.int32)
    # strade lastricate con bordo di neve
    st = np.zeros((h, w), np.uint8)
    for pts, sw in streets.STREETS:
        cv2.polylines(st, [P(pts)], False, 255, max(1, int(round(sw * f))), cv2.LINE_AA, shift=4)
    for pl in streets.PLAZAS:
        cv2.fillPoly(st, [P(pl)], 255, cv2.LINE_AA, shift=4)
    stf = st.astype(np.float32)[..., None] / 255
    img = img * (1 - stf) + np.array(PAVE, np.float32) * stf
    er = cv2.erode(st, disk(max(1, int(2 * f)))).astype(np.float32)[..., None] / 255
    edge = np.clip(stf - er, 0, 1)
    img = img * (1 - edge) + np.array(PAVE_EDGE, np.float32) * edge
    # ombre
    sh = np.zeros((h, w), np.uint8)
    cv2.fillPoly(sh, [P(p) for p in S.shadows], 255, cv2.LINE_AA, shift=4)
    shf = cv2.GaussianBlur(sh.astype(np.float32) / 255, (0, 0), 0.8 * f)[..., None] * 0.32
    img = img * (1 - shf) + np.array(SHADOW, np.float32) * shf
    for z, prims in sorted(S.items, key=lambda t: t[0]):
        for p in prims:
            if p[0] == 'poly':
                cv2.fillPoly(img, [P(p[1])], tuple(map(float, p[2])), cv2.LINE_AA, shift=4)
            else:
                (cx, cy), r, c = p[1], p[2], p[3]
                cv2.circle(img, (int((cx - CX0) * f * 16), int((cy - CY0) * f * 16)), max(1, int(r * f * 16)),
                           tuple(map(float, c)), -1, cv2.LINE_AA, shift=4)
    img = np.clip(img, 0, 1)
    if out:
        cv2.imwrite(out, cv2.cvtColor((img * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    return img


if __name__ == '__main__':
    import sys
    S = build()
    print('oggetti', len(S.items), 'ombre', len(S.shadows))
    f = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    render_raster(S, f, '/private/tmp/claude-501/s/911403561671/scratchpad/work/vil.jpg')


ZONES = [  # (centro px, raggi px, colore pastello)
    ((557, 1192), (175, 125), hexc('#D8CAF6')),
    ((1352, 778), (165, 135), hexc('#CDEBC6')),
    ((1608, 1073), (305, 255), hexc('#FBCDE5')),
    ((2296, 1380), (185, 165), hexc('#C4EEE2')),
]


def zone_poly(c, r, seed=0):
    g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 3)
    pts = []
    for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
        k = 1 + 0.06 * math.sin(3 * a + ph[0]) + 0.04 * math.sin(5 * a + ph[1]) + 0.03 * math.sin(8 * a + ph[2])
        pts.append((c[0] + r[0] * k * math.cos(a), c[1] + r[1] * k * math.sin(a)))
    return pts


def build_forest():
    import island
    from layout import S as SPX
    F = Scene()
    boxes = list(SPECIAL.values())
    def blocked(x, y, r):
        for a, b, c, d in boxes:
            if a - r < x < c + r and b - r < y < d + r:
                return True
        return False
    for dcm, step, rmin, rmax in ((0.9, 1.45, 0.78, 0.98), (2.1, 1.6, 0.7, 0.92), (3.3, 2.2, 0.6, 0.85)):
        for p in island.offset_outline(dcm, step):
            jx, jy = rng.uniform(-0.3, 0.3, 2)
            x, y = island.cm2src(p[0] + jx, p[1] + jy)
            r = rng.uniform(rmin, rmax) * SPX
            if blocked(x, y, r):
                continue
            if dcm > 3 and rng.random() < 0.35:
                continue
            fir(F, x, y, r, lights=rng.random() < 0.45, star=False)
    return F
