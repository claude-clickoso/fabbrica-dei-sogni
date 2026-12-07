# Carosello social 4:5 (1080x1350) dal cartello 145x96: stessi dati e stessi componenti di cartello.py
# uso: FDS_ASSETS=../assets python3 social.py <cartella_uscita>
import sys, os, io, numpy as np, cv2, fitz
from PIL import Image as PI
import cartello as C
from cartello import card, dated_list, named_list, fit, wrap, TAN, SUB, QR_CLIP
from scene import *
from branding import logo_colorato, stemma
from compose import BANNER
from render2 import draw_shadow

SW, SH = 40.0, 50.0                      # slide in cm "di poster" (4:5)
OUT_W, SS = 1080, 2                      # larghezza finale, supersampling
PX = OUT_W * SS / SW                     # px per cm in render
MAG, MER, ORA, ORA_D = hx('#E4108F'), hx('#B00C6E'), hx('#F0612F'), hx('#C94A1E')
URL = 'lafabbricadeisogni.eventicomunemarsala.it'
TOP, BOT = 9.2, 46.0                     # area contenuti


def sky(seed, E=()):
    """cielo blu con alone e stelle, come il cartello (RGB, pagina con abbondanza)"""
    w, h = int(round((SW + 2 * BLEED) * PX)), int(round((SH + 2 * BLEED) * PX))
    yy, xx = np.mgrid[0:h // 8, 0:w // 8].astype(np.float32)
    lw, lh = w // 8, h // 8
    rr = np.sqrt(((xx - lw * 0.55) / (lw * 0.75)) ** 2 + ((yy - lh * 0.45) / (lh * 0.7)) ** 2)
    t = np.clip(rr, 0, 1)[..., None] ** 1.3
    c0 = np.array([0x3A, 0x4A, 0x9A], np.float32); c1 = np.array([0x13, 0x19, 0x3D], np.float32)
    out = cv2.resize(c0 * (1 - t) + c1 * t, (w, h), interpolation=cv2.INTER_CUBIC)
    out = np.clip(out, 0, 255).astype(np.uint8)
    rng = np.random.default_rng(seed)
    boxes = []                              # niente stelle dietro ai testi
    for e in E:
        if isinstance(e, Text):
            tw_ = e.width(); x = e.x - (tw_ / 2 if e.al == 'c' else tw_ if e.al == 'r' else 0)
            boxes.append(((x - 0.6 + BLEED) * PX, (e.y - e.s - 0.5 + BLEED) * PX,
                          (x + tw_ + 0.6 + BLEED) * PX, (e.y + 0.3 * e.s + 0.5 + BLEED) * PX))
    for _ in range(int(SW * SH * 0.12)):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes):
            continue
        rad = rng.choice([0.05, 0.07, 0.1, 0.14], p=[0.5, 0.3, 0.15, 0.05]) * PX
        col = (255, 255, 255) if rng.random() < 0.75 else (255, 214, 110)
        bg = out[int(y), int(x)].astype(np.float32)
        halo = tuple(float(v) for v in 0.45 * np.array(col, np.float32) + 0.55 * bg)
        cv2.circle(out, (int(x * 16), int(y * 16)), max(1, int(rad * 2.6 * 16)), halo, -1, cv2.LINE_AA, shift=4)
        cv2.circle(out, (int(x * 16), int(y * 16)), max(1, int(rad * 16)), col, -1, cv2.LINE_AA, shift=4)
    b = io.BytesIO(); PI.fromarray(out).save(b, 'PNG'); return b.getvalue()


def chrome(E, n, tot):
    """testata piccola (logo + nome evento + numero slide) e piede con il link"""
    E += logo_colorato(4.6, 4.6, 6.2)
    E.append(Text(8.6, 4.1, 'LA FABBRICA DEI SOGNI', F_BOLD, 2.1, WHITE))
    E.append(Text(8.6, 6.3, 'IL NATALE DI MARSALA · DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027', F_SEMI,
                  fit('IL NATALE DI MARSALA · DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027', F_SEMI, 25.5, 1.15), SUB, spacing=0.03))
    E.append(Text(SW - 1.6, 4.1, f'{n}/{tot}', F_BOLD, 1.6, WHITE, align='r'))
    E.append(Text(1.6, SH - 1.75, 'PROGRAMMA COMPLETO: ' + URL.upper(), F_SEMI, 1.05, WHITE, spacing=0.03))
    if n < tot:
        E.append(Text(SW - 1.6, SH - 1.75, 'SCORRI ›', F_BOLD, 1.3, SUB, align='r', spacing=0.05))


def fill(E, fn, x0=1.6, x1=SW - 1.6, kmax=1.2):
    """scala massima (<= kmax) che sta nell'area; contenuto centrato in verticale"""
    lo, hi = 0.5, kmax
    if fn([], x0, TOP, x1, hi) <= BOT: lo = hi
    else:
        for _ in range(16):
            k = (lo + hi) / 2
            if fn([], x0, TOP, x1, k) <= BOT: lo = k
            else: hi = k
    h = fn([], x0, TOP, x1, lo) - TOP
    fn(E, x0, TOP + (BOT - TOP - h) / 2, x1, lo)
    return lo


# ------------------------------------------------------------------ contenuti delle slide
def regni(sub):
    def fn(E, x0, y0, x1, k):
        old = C.REGNI; C.REGNI = sub
        try: return C.col_regni(E, x0, y0, x1, k)
        finally: C.REGNI = old
    return fn


def palco(E, x0, y0, x1, k):
    base = dated_list(C.PALCO, x0, x1, 9.6 * k, k, RED)
    def fn(E, y):
        y = base(E, y) + 0.3 + 1.2 * k * CAP
        E.append(Text(x0 + 1.2, y, C.PALCO_NOTE, F_BOLD, 1.2 * k, GREEN))
        return y + 0.2
    return card(E, x0, y0, x1, 'IL PALCO DEI SOGNI', RED, fn, sub='PIAZZA DELLA REPUBBLICA')


def teatri(E, x0, y0, x1, k):
    return card(E, x0, y0, x1, 'I TEATRI DEL NATALE', GREEN, dated_list(C.TEATRI, x0, x1, 9.6 * k, k, GREEN),
                sub='TEATRO COMUNALE E. SOLLIMA · TEATRO IMPERO')


def tutti(E, x0, y0, x1, k):
    return card(E, x0, y0, x1, 'TUTTI I GIORNI DALLE 17 ALLE 20', RED, named_list(C.TUTTI, x0, x1, k, RED, 1))


def cantiere(E, x0, y0, x1, k):
    return card(E, x0, y0, x1, 'IL CANTIERE DEI SOGNI', ORA, dated_list(C.CANTIERE, x0, x1, 9.6 * k, k, ORA_D),
                sub='HUB TURISTICO · MONUMENTO AI MILLE · MARSALA ON THE JOB')


def meraviglie(E, x0, y0, x1, k):
    return card(E, x0, y0, x1, 'LE MERAVIGLIE', MAG, named_list(C.WEEKEND, x0, x1, k, MER, 1))


def contrade(E, x0, y0, x1, k):
    return card(E, x0, y0, x1, 'FUORI DAL CENTRO, NELLE CONTRADE', GREEN, named_list(C.CONTRADE, x0, x1, k, GREEN, 1))


# ------------------------------------------------------------------ copertina e chiusura
def cover(E):
    E += logo_colorato(SW / 2, 11.6, 18.6)
    px0, py0, px1, py1 = 2.2, 22.6, SW - 2.2, 38.4
    E.append(RRect(px0, py0, px1, py1, 2.0, RED, stroke=WHITE, sw=0.3))
    w = px1 - px0 - 3.0; cx = SW / 2
    L = [('OLTRE 100 APPUNTAMENTI', F_BOLD, fit('OLTRE 100 APPUNTAMENTI', F_BOLD, w), WHITE, 0),
         ('DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027', F_BOLD, fit('DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027', F_BOLD, w * 0.86), WHITE, 0.03),
         ('DENTRO E FUORI LA FABBRICA DEI SOGNI:', F_SEMI, fit('DENTRO E FUORI LA FABBRICA DEI SOGNI:', F_SEMI, w * 0.8), SUB, 0),
         ('IN CENTRO CITTÀ E NELLE CONTRADE', F_SEMI, fit('DENTRO E FUORI LA FABBRICA DEI SOGNI:', F_SEMI, w * 0.8), SUB, 0)]
    gaps = [1.5, 1.6, 0.7]
    Ht = sum(l[2] * CAP for l in L) + sum(gaps)
    y = (py0 + py1) / 2 - Ht / 2
    for i, (t, f, s, c, sp) in enumerate(L):
        y += s * CAP
        E.append(Text(cx, y, t, f, s, c, align='c', spacing=sp))
        if i < len(gaps): y += gaps[i]
    # stemma Città di Marsala + invito a scorrere
    st_w, cap_w = 3.6, 6.4
    _, st_h = stemma(0, 0, st_w, cap_w=cap_w, gap=0.35)
    bx0, by1 = 2.2, SH - 2.2; bx1, by0 = bx0 + cap_w + 1.6, by1 - st_h - 1.2
    E.append(RRect(bx0, by0, bx1, by1, 1.0, WHITE, shadow=False))
    E += stemma((bx0 + bx1) / 2 - st_w / 2, by0 + 0.6, st_w, cap_w=cap_w, gap=0.35)[0]
    cy = (by0 + by1) / 2
    s = 1.9
    E.append(Text(SW - 2.2, cy - 0.35, 'TUTTI GLI EVENTI', F_BOLD, s, WHITE, align='r', spacing=0.03))
    E.append(Text(SW - 2.2, cy + 0.35 + s * CAP, 'SCORRI ›', F_BOLD, s, SUB, align='r', spacing=0.06))


def closing(E):
    E += logo_colorato(SW / 2, 9.4, 13.5)
    x0, y0, x1, y1 = 4.0, 18.2, SW - 4.0, 44.6
    E.append(RRect(x0, y0, x1, y1, 2.0, WHITE, stroke=RED, sw=0.55))
    qs = 15.5; qx = SW / 2 - qs / 2
    E.append(PdfPage((qx, y0 + 1.6, qx + qs, y0 + 1.6 + qs), fitz.open(BANNER), 0, clip=QR_CLIP))
    w = x1 - x0 - 3.0
    y = y0 + 1.6 + qs + 1.0
    rows = [('INQUADRA IL QR CODE', RED, F_BOLD, fit('INQUADRA IL QR CODE', F_BOLD, w * 0.62)),
            ('E SCOPRI IL PROGRAMMA COMPLETO GIORNO PER GIORNO', GREEN, F_BOLD,
             fit('E SCOPRI IL PROGRAMMA COMPLETO GIORNO PER GIORNO', F_BOLD, w)),
            (URL, INK, F_SEMI, fit(URL, F_SEMI, w * 0.8))]
    for t, c, f, s in rows:
        y += s * CAP
        E.append(Text(SW / 2, y, t, f, s, c, align='c'))
        y += 0.9


# ------------------------------------------------------------------ render
def render(E, out_png, seed):
    doc = fitz.open(); page = doc.new_page(width=(SW + 2 * BLEED) * PT, height=(SH + 2 * BLEED) * PT)
    page.insert_image(page.rect, stream=sky(seed, E))
    for e in E:
        if getattr(e, 'shadow', False):
            draw_shadow(page, e, lambda c: c)
        e.draw(page, None)
    trim = fitz.Rect(BLEED * PT, BLEED * PT, (BLEED + SW) * PT, (BLEED + SH) * PT)
    pm = page.get_pixmap(matrix=fitz.Matrix(PX / PT, PX / PT), clip=trim, colorspace=fitz.csRGB)
    im = PI.frombytes('RGB', (pm.width, pm.height), pm.samples)
    im = im.resize((OUT_W, int(round(OUT_W * SH / SW))), PI.LANCZOS)
    im.save(out_png, optimize=True)
    return im.size


SLIDES = [('copertina', None), ('regni-1', regni(C.REGNI[:3])), ('regni-2', regni(C.REGNI[3:6])),
          ('regni-3', regni(C.REGNI[6:])), ('palco', palco), ('teatri', teatri), ('tutti-i-giorni', tutti),
          ('cantiere', cantiere),
          ('meraviglie', meraviglie), ('contrade', contrade), ('programma-completo', None)]

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    tot = len(SLIDES)
    for i, (name, fn) in enumerate(SLIDES, 1):
        E = []
        if name == 'copertina': cover(E)
        elif name == 'programma-completo': closing(E); chrome_n = None
        else:
            chrome(E, i, tot); k = fill(E, fn); print(name, 'scala', round(k, 2))
        if name == 'programma-completo':
            E.append(Text(SW / 2, SH - 2.4, 'COMUNE DI MARSALA · LA FABBRICA DEI SOGNI 2026', F_SEMI, 1.1, WHITE, align='c', spacing=0.05))
        sz = render(E, f'{out}/{i:02d}_{name}.png', i)
    print('ok', tot, sz)
