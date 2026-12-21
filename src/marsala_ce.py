# Esecutivo "Marsala C'è" 220x140 mm (abbondanza 3 mm), CMYK FOGRA39
#  - metà sinistra 110x140: locandina dell'evento (immagine del cliente)
#  - metà destra 110x140: programma della Fabbrica dei Sogni da una data in poi (dati dal sito)
# uso: python3 marsala_ce.py <uscita> <cartella_materiale> <out.pdf>      uscita: 18dic | 23dic
#  18dic: L*Albero*.png con i loghi sostituiti: LOGO UMAT PDF.pdf, Immagine ChatGPT … 11_25_58 (Accademia dei Monsù),
#         … 11_26_07 (stemma Comune), … 11_27_42 (Clickoso bianco) + timbro FdS a destra dell'albero
#  23dic: immagine-77*.png (Capodanno con Mario Venuti) a tutta larghezza, fondo esteso in abbondanza
import sys, io, re, glob, numpy as np, cv2, fitz
from PIL import Image as PI, ImageCms
import scene, render2, render, fix_smask
from scene import *
from cartello import wrap, fit, TAN, SUB, QR_CLIP
from branding import logo_colorato, stemma, LOGO_R, DECL
from compose import BANNER
from render2 import draw_shadow

TW, TH, BL, HALF = 22.0, 14.0, 0.3, 11.0          # cm: rifilo, abbondanza, metà
PW_, PH_ = TW + 2 * BL, TH + 2 * BL
TR = fitz.Matrix(1, 1)


def P(x, y):                                       # cm del rifilo -> punto pagina
    return fitz.Point((x + BL) * PT, (y + BL) * PT)


def R(x0, y0, x1, y1):
    return fitz.Rect(P(x0, y0), P(x1, y1))


_tr = {}
def to_cmyk_img(im):
    """PIL RGB -> PIL CMYK FOGRA39 percettivo"""
    if 'p' not in _tr:
        _tr['p'] = ImageCms.buildTransform(render.SRGB, render.FOGRA, 'RGB', 'CMYK',
                                           renderingIntent=ImageCms.Intent.PERCEPTUAL)
    return ImageCms.applyTransform(im.convert('RGB'), _tr['p'])


def cmyk_flate(im):
    """PIL RGB -> fitz.Pixmap CMYK senza perdita (niente artefatti JPEG sui bordi netti)"""
    c = to_cmyk_img(im)
    return fitz.Pixmap(fitz.csCMYK, c.width, c.height, c.tobytes(), False)


def cmyk_jpeg(im, q=95):
    b = io.BytesIO(); to_cmyk_img(im).save(b, 'JPEG', quality=q, subsampling=0); return b.getvalue()


def cmyk_pixmap(rgba):
    """PIL RGBA -> fitz.Pixmap CMYK con alfa (compressione senza perdita)"""
    c = np.asarray(to_cmyk_img(rgba.convert('RGB')))
    a = np.asarray(rgba.getchannel('A'))[..., None]
    return fitz.Pixmap(fitz.csCMYK, rgba.width, rgba.height, np.concatenate([c, a], 2).tobytes(), True)


# ================================================================== metà sinistra: locandina evento
CREAM_BG = np.array([254, 246, 237])
SEARCH = {'stemma': (80, 5, 216, 188), 'monsu': (445, 5, 635, 188), 'umat': (700, 8, 970, 182),
          'clickoso': (925, 1411, 1020, 1488)}


def materiali(M):
    g = lambda p: sorted(glob.glob(f'{M}/{p}'))[0]
    return dict(albero=g('L*Albero*.png'), umat=g('LOGO UMAT*.pdf'), monsu=g('Immagine*11_25_58*.png'),
                stemma=g('Immagine*11_26_07*.png'), clickoso=g('Immagine*11_27_42*.png'))


def crop_alpha(im):
    return im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())


def logo_umat(pdf):
    d = fitz.open(pdf); x = d[0].get_images(full=True)[0]
    base = fitz.Pixmap(d, x[0]); mask = fitz.Pixmap(d, x[1])
    im = PI.frombytes('RGB', (base.width, base.height), base.samples).convert('RGBA')
    im.putalpha(PI.frombytes('L', (mask.width, mask.height), mask.samples))
    return crop_alpha(im)


def left_panel(M):
    """(jpeg CMYK della locandina ripulita ed estesa al pannello, rettangolo cm, loghi [(pixmap, rect)])"""
    m = materiali(M)
    a = np.asarray(PI.open(m['albero']).convert('RGB')).copy()
    h, w = a.shape[:2]
    boxes, mask = {}, np.zeros((h, w), np.uint8)
    for k, (x0, y0, x1, y1) in SEARCH.items():
        reg = a[y0:y1, x0:x1].astype(int)
        if k == 'clickoso':
            mk = reg.mean(2) > 150                           # scritta bianca sulla fascia bordeaux
        else:
            mk = np.abs(reg - CREAM_BG).sum(2) > 45
        mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        ys, xs = np.nonzero(mk)
        boxes[k] = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
        mask[y0:y1, x0:x1] |= mk
    mask = cv2.dilate(mask * 255, np.ones((9, 9), np.uint8))
    a = cv2.inpaint(a, mask, 7, cv2.INPAINT_TELEA)

    # bordo crema/fascia bordeaux pulito: nell'originale c'è un filo bianco con alone,
    # più marcato nel riquadro del vecchio logo Clickoso (si vede alzando la saturazione)
    yb = next(y for y in range(int(h * 0.85), h) if a[y, 30, 1] < 90)        # prima riga piena della fascia
    xs = slice(0, SEARCH['clickoso'][0])                                       # crema fuori dal vecchio riquadro
    ref = np.median(a[yb - 10, xs].astype(np.float32), 0)
    for y in range(yb - 24, yb - 1):
        row = np.median(a[y, xs].astype(np.float32), 0) if y < yb - 10 else ref
        a[y] = np.round(row).astype(np.uint8)
    bar = np.median(a[yb + 4:yb + 11].astype(np.float32), 0)                  # fascia, colonna per colonna
    a[yb - 1:yb + 4] = np.round(bar).astype(np.uint8)[None]

    # adattamento al pannello 110x140: altezza piena, fondo crema e fascia estesi ai lati e in abbondanza
    ppc = h / TH
    ix0 = (HALF - w / ppc) / 2                                # x della locandina nel rifilo (cm)
    L = int(round((ix0 + BL) * ppc)); Rr = int(round((HALF + 0.15 - ix0 - w / ppc) * ppc))
    T = B = int(round(BL * ppc))
    sm = a.astype(np.float32)
    def edge_col(c):                                          # colonna di bordo ammorbidita, fascia esclusa
        c = c.mean(1, keepdims=True)
        yb = next(y for y in range(int(h * 0.85), h) if c[y, 0, 1] < 90)   # inizio fascia bordeaux
        out = c.copy()
        out[:yb - 2] = cv2.GaussianBlur(c[:yb - 2], (1, 0), 0, sigmaY=6)
        out[yb + 1:] = cv2.GaussianBlur(c[yb + 1:], (1, 0), 0, sigmaY=6)
        return out
    col_l, col_r = edge_col(sm[:, :3]), edge_col(sm[:, -3:])
    ext = np.concatenate([np.repeat(col_l, L, 1), sm, np.repeat(col_r, Rr, 1)], 1)
    ext = np.concatenate([np.repeat(ext[:1], T, 0), ext, np.repeat(ext[-1:], B, 0)], 0)
    out = PI.fromarray(np.clip(ext, 0, 255).astype(np.uint8))
    rect = (ix0 - L / ppc, -T / ppc, ix0 + (w + Rr) / ppc, TH + B / ppc)

    def place(img, box, align='c'):
        bx0, by0, bx1, by1 = [v / ppc for v in box]
        bw, bh = bx1 - bx0, by1 - by0
        s = min(bw / img.width, bh / img.height)
        ww, hh = img.width * s, img.height * s
        cx, cy = ix0 + (bx0 + bx1) / 2, (by0 + by1) / 2
        return cmyk_pixmap(img), (cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)

    st = crop_alpha(PI.open(m['stemma']).convert('RGBA'))
    mo = crop_alpha(PI.open(m['monsu']).convert('RGBA'))
    um = logo_umat(m['umat'])
    ck = crop_alpha(PI.open(m['clickoso']).convert('RGBA'))
    logos = [place(st, boxes['stemma']), place(mo, boxes['monsu']), place(um, boxes['umat']),
             place(ck, boxes['clickoso'])]
    return cmyk_flate(out), rect, logos, boxes


def stretch(a, L, Rr, T, B, sig=6):
    """estende l'immagine (float32 HxWx3) con le colonne/righe di bordo ammorbidite"""
    def blur(c, ax):                                      # ax 0: lungo y (colonna), 1: lungo x (riga)
        return cv2.GaussianBlur(c, (1, 0), 0.01, sigmaY=sig) if ax == 0 else cv2.GaussianBlur(c, (0, 1), sig, sigmaY=0.01)
    col_l = blur(a[:, :3].mean(1, keepdims=True), 0); col_r = blur(a[:, -3:].mean(1, keepdims=True), 0)
    a = np.concatenate([np.repeat(col_l, L, 1), a, np.repeat(col_r, Rr, 1)], 1)
    row_t = blur(a[:3].mean(0, keepdims=True), 1); row_b = blur(a[-3:].mean(0, keepdims=True), 1)
    return np.concatenate([np.repeat(row_t, T, 0), a, np.repeat(row_b, B, 0)], 0)


def left_poster(M, pattern, up=2):
    """locandina a tutta larghezza del pannello (11 cm), centrata in altezza; fondo esteso fino all'abbondanza"""
    im = PI.open(sorted(glob.glob(f'{M}/{pattern}'))[0]).convert('RGB')
    a = cv2.resize(np.asarray(im), None, fx=up, fy=up, interpolation=cv2.INTER_LANCZOS4)  # interpolazione per il RIP
    h, w = a.shape[:2]
    ppc = w / HALF
    iy0 = (TH - h / ppc) / 2
    L = int(round(BL * ppc)); Rr = int(round(0.15 * ppc))
    T = int(round((iy0 + BL) * ppc)); B = int(round((TH - iy0 - h / ppc + BL) * ppc))
    ext = stretch(a.astype(np.float32), L, Rr, T, B)
    out = PI.fromarray(np.clip(ext, 0, 255).astype(np.uint8))
    rect = (-L / ppc, iy0 - T / ppc, HALF + Rr / ppc, iy0 + (h + B) / ppc)
    print('locandina', im.size, 'ppi alla misura finale', round(im.width / (HALF / 2.54)), 'altezza cm', round(h / ppc, 2))
    return cmyk_flate(out), rect, [], {}


# ================================================================== metà destra: programma da una data in poi
# progettata su una pagina "virtuale" larga 40 (come le slide) e poi ridotta a 110 mm
VW = 40.0; VS = VW / HALF; VH = TH * VS; VB = BL * VS
M_ = 1.2
BROWN = hx('#7A5A48')

# dati dal sito (fds_list_program 20/12/2026 – 06/01/2027, letto il 16/12)
DAYS_18 = [
    ('DOM 20 DIC', [
        ('Il Record dei Sogni – l’albero di cassata da record', 'Complesso monumentale San Pietro'),
        ('Babbo Natale in Vespa', 'per le vie del centro storico, 16–20'),
        ('Canto di Natale con Phantasya', 'Monumento ai Mille, 17–20'),
    ]),
    ('LUN 21 DIC', [('Concerto di Natale dell’IC De Gasperi', 'Teatro Impero')]),
    ('MAR 22 DIC', [('Natale Eclettico', 'Piazza della Repubblica, 17–20 e 21–24')]),
    ('MER 23 DIC', [
        ('Concerto di Natale MeMA Symphony', 'Teatro Impero, ore 21'),
        ('La Voce del Natale', 'anche il 24, Piazza dell’Addolorata'),
    ]),
    ('SAB 26 DIC', [('Xmas Candlelight Concert', 'Piazza del Carmine, ore 20')]),
    ('DOM 27 DIC', [
        ('Vivo coi sogni appesi – Vieni nel mio cuore, Ultimo Tribute Band', 'Piazza della Repubblica, ore 21'),
        ('Canto di Natale – lettura teatrale', 'Palazzo VII Aprile, ore 17 e 18'),
        ('Così Celeste', 'Teatro Impero, ore 18:30'),
        ('Amurispina', 'Teatro Comunale Sollima, ore 21'),
    ]),
    ('LUN 28 DIC', [('Deborah Moncrief & New Millennium Gospel Singers', 'Teatro Impero')]),
    ('MAR 29 DIC', [('La Fabbrica delle Note all’Itriella', 'anche il 30 dicembre e il 1° gennaio, ore 18')]),
    ('MER 30 DIC', [('Il Natale che ci unisce', 'per le vie del centro storico, ore 16:30')]),
    ('GIO 31 DIC', [('Capodanno in piazza con Mario Venuti', 'Piazza della Repubblica, ore 22')]),
    ('DOM 3 GEN', [('Natale in Musical', 'Piazza della Repubblica')]),
    ('LUN 4 GEN', [
        ('Christmas Brass Song', 'Ex Chiesa dell’Itriella'),
        ('SdG Christmas Edition – basket 3x3', 'anche il 5, Piazza della Vittoria'),
    ]),
    ('MAR 5 GEN', [('Racconto di Natale – un viaggio musicale a cappella', 'Palazzo VII Aprile')]),
    ('MER 6 GEN', [('La Befana scende dal Palazzo', 'Palazzo VII Aprile')]),
]

VISITARE_18 = [
    ('Mostra dei Presepi', 'Chiesa di S. Antonino, fino al 6 gennaio'),
    ('XXI Concorso «Il Presepe più Bello»', 'Ufficio Turistico, dal 22 dicembre'),
    ('Officina dei Regali', 'Ex Chiesa di San Giovannello, fino al 24 dicembre'),
    ('Il Carretto dei Sogni', 'Via Garibaldi, fino al 6 gennaio'),
    ('Il tendone delle Dolcezze', 'San Pietro, 26 e 27 dicembre, 2 e 3 gennaio'),
    ('Al cinema con animazione teatrale', 'San Pietro, 20 e 27 dicembre e 3 gennaio, ore 17'),
]

PRESEPI_18 = [
    ('Plesso San Carlo', 'Grotta della Chiesa di Santa Venera, 20–22 dicembre'),
    ('Ciavolo', '26 e 27 dicembre, 2, 3, 5 e 6 gennaio, 16–21'),
    ('Gravano', '26–29 dicembre e 2–6 gennaio, 16–20:30'),
]

# dati dal sito (fds_list_program 23/12/2026 – 06/01/2027, letto il 21/12)
DAYS_23 = [                     # esclusi per leggibilità i laboratori al Social Housing AMAbilina
    ('MER 23 DIC', [
        ('Concerto di Natale dell’IC «Mario Nuccio»', 'Piazza della Repubblica, ore 16:30'),
        ('Natale Eclettico', 'Piazza della Repubblica, 17–20 e 21–24'),
        ('Degustazione di vino natalizia', 'Monumento ai Mille, 18:30–23:30'),
        ('Concerto di Natale MeMA Symphony', 'Teatro Impero, ore 21'),
        ('La Voce del Natale', 'anche il 24, Piazza dell’Addolorata'),
    ]),
    ('SAB 26 DIC', [
        ('Marsala On the Road', 'itinerante, pomeriggio'),
        ('Xmas Candlelight Concert', 'Piazza del Carmine, ore 20'),
    ]),
    ('DOM 27 DIC', [
        ('Canto di Natale – lettura teatrale', 'Palazzo VII Aprile, ore 17 e 18'),
        ('Così Celeste', 'Teatro Impero, ore 18:30'),
        ('Amurispina', 'Teatro Comunale Sollima, ore 21'),
        ('Vivo coi sogni appesi – Vieni nel mio cuore, Ultimo Tribute Band', 'Piazza della Repubblica, ore 21'),
    ]),
    ('LUN 28 DIC', [
        ('Passione e radici', 'Palazzo Fici, ore 18'),
        ('Deborah Moncrief & New Millennium Gospel Singers', 'Teatro Impero'),
    ]),
    ('MAR 29 DIC', [
        ('La Fabbrica delle Note all’Itriella', 'anche il 30 dicembre e il 1° gennaio, ore 18'),
    ]),
    ('MER 30 DIC', [
        ('Il Natale che ci unisce', 'per le vie del centro storico, ore 16:30'),
    ]),
    ('GIO 31 DIC', [('Capodanno in piazza con Mario Venuti', 'Piazza della Repubblica, ore 22')]),
    ('DOM 3 GEN', [
        ('Flash mob delle scuole di danza', 'Espressione Danza, dalla Chiesa Madre a Porta Garibaldi, ore 17'),
        ('Natale in Musical', 'Piazza della Repubblica'),
    ]),
    ('LUN 4 GEN', [
        ('SdG Christmas Edition – basket 3x3', 'anche il 5, Piazza della Vittoria, 9:30–20'),
        ('Christmas Brass Song', 'Ex Chiesa dell’Itriella'),
    ]),
    ('MAR 5 GEN', [
        ('Racconto di Natale – un viaggio musicale a cappella', 'Palazzo VII Aprile'),
        ('Natale in contrada', 'Parco Sutana, la Befana e i Re Magi'),
    ]),
    ('MER 6 GEN', [
        ('Flash mob delle scuole di danza', 'Diavoli Rossi, da Porta Garibaldi verso la Chiesa Madre, ore 17'),
        ('La Befana scende dal Palazzo', 'Palazzo VII Aprile'),
    ]),
]
VISITARE_23 = [
    ('Mostra dei Presepi', 'Chiesa di S. Antonino, fino al 6 gennaio'),
    ('XXI Concorso «Il Presepe più Bello»', 'Ufficio Turistico, fino al 6 gennaio'),
    ('Nessun pezzo mancante – il presepe di tutti', 'Madonna della Sapienza (Sappusi), fino al 6 gennaio'),
    ('Officina dei Regali', 'Ex Chiesa di San Giovannello, fino al 24 dicembre'),
    ('Il Carretto dei Sogni', 'Via Garibaldi, fino al 6 gennaio'),
    ('Il tendone delle Dolcezze', 'San Pietro, 26 e 27 dicembre, 2 e 3 gennaio'),
    ('Al cinema con animazione teatrale', 'San Pietro, 27 dicembre e 3 gennaio, ore 17'),
]
PRESEPI_23 = [
    ('Ciavolo', '26 e 27 dicembre, 2, 3, 5 e 6 gennaio, 16–21'),
    ('Gravano', '26–29 dicembre e 2–6 gennaio, 16–20:30'),
]

USCITE = {
    '18dic': dict(days=DAYS_18, visitare=VISITARE_18, presepi=PRESEPI_18, dal='20 DICEMBRE', left='albero',
                  title="Marsala C'è – L'Albero dei Sogni e programma La Fabbrica dei Sogni 220x140 mm"),
    '23dic': dict(days=DAYS_23, visitare=VISITARE_23, presepi=PRESEPI_23, dal='23 DICEMBRE', left='immagine-77*.png',
                  title="Marsala C'è – Capodanno con Mario Venuti e programma La Fabbrica dei Sogni 220x140 mm"),
}
U = USCITE['18dic']


def rich(runs, size, width):
    """runs [(testo, font, colore)] -> righe [[(x, testo, font, colore)]] con a capo per parola"""
    words = []
    for t, f, c in runs:
        for i, wd in enumerate(t.split(' ')):
            if wd: words.append((wd, f, c))
    lines, cur, x = [], [], 0.0
    for wd, f, c in words:
        sp = tw(' ', f, size) if cur else 0
        ww = tw(wd, f, size)
        if cur and x + sp + ww > width:
            lines.append(cur); cur, x, sp = [], 0.0, 0
        cur.append([x + sp, wd, f, c]); x += sp + ww
    if cur: lines.append(cur)
    out = []
    for ln in lines:                                  # unisce parole contigue con lo stesso font
        merged = []
        for x, wd, f, c in ln:
            if merged and merged[-1][2] == f and merged[-1][3] == c:
                merged[-1][1] += ' ' + wd
            else:
                merged.append([x, wd, f, c])
        out.append(merged)
    return out


def ev_lines(E, title, det, x, y, size, width, tcol):
    runs = [(title, F_BOLD, tcol)] + ([(det, F_SEMI, BROWN)] if det else [])
    lines = rich(runs, size, width)
    for j, ln in enumerate(lines):
        for xx, t, f, c in ln:
            if E is not None: E.append(Text(x + xx, y + j * size * 1.18, t, f, size, c))
    return y + (len(lines) - 1) * size * 1.18


def mini_card(E, x0, y0, x1, title, col, body, k):
    th = 2.7 * k if title else 0
    E0 = len(E)
    y = body(E, y0 + th + 0.75 * k)
    y1 = y + 0.75 * k
    hdr = [RRect(x0, y0, x1, y1, 0.9, CREAM, stroke=WHITE, sw=0.22)]
    if not title:
        E[E0:E0] = hdr; return y1
    s = min(fit(title, F_BOLD, x1 - x0 - 1.6), 1.55 * k)
    E[E0:E0] = hdr + [RRect(x0, y0, x1, y0 + th, 0.9, col, shadow=False),
                RRect(x0, y0 + th - 0.9, x1, y0 + th, 0.01, col, shadow=False),
                Text(x0 + 0.7, y0 + th / 2 + s * CAP / 2, title, F_BOLD, s, WHITE, spacing=0.04)]
    return y1


def agenda(days, x0, x1, k):
    s = 1.08 * k; gut = 5.4 * k; pad = 0.7
    def fn(E, y):
        for i, (d, evs) in enumerate(days):
            yb = y + s * CAP
            E.append(Text(x0 + pad, yb, d, F_BOLD, s, RED))
            for j, (t, det) in enumerate(evs):
                yb = ev_lines(E, t, det, x0 + pad + gut, yb, s, x1 - x0 - 2 * pad - gut, INK)
                if j < len(evs) - 1: yb += s * 1.18 + 0.1 * k
            y = yb + 0.45 * k
            if i < len(days) - 1:
                E.append(Path([(x0 + pad, y - 0.05), (x1 - pad, y - 0.05)], stroke=TAN, sw=0.05, shadow=False))
                y += 0.4 * k
        return y
    return fn


def elenco(items, x0, x1, k, col):
    s = 1.0 * k; pad = 0.7
    def fn(E, y):
        for i, (t, det) in enumerate(items):
            yb = y + s * CAP
            E.append(Circle((x0 + pad + 0.22 * k, yb - 0.36 * s), 0.2 * k, col, shadow=False))
            yb = ev_lines(E, t, det, x0 + pad + 0.75 * k, yb, s, x1 - x0 - 2 * pad - 0.75 * k, INK)
            y = yb + 0.38 * k
        return y
    return fn


def right_content(E, k, split):
    TOP = 8.7
    xm = VW / 2
    a = mini_card(E, M_, TOP, xm - 0.3, 'GIORNO PER GIORNO', RED, agenda(U['days'][:split], M_, xm - 0.3, k), k)
    b = mini_card(E, xm + 0.3, TOP, VW - M_, None, RED, agenda(U['days'][split:], xm + 0.3, VW - M_, k), k)
    b = mini_card(E, xm + 0.3, b + 0.6, VW - M_, 'DA VISITARE', GREEN, elenco(U['visitare'], xm + 0.3, VW - M_, k, GREEN), k)
    b = mini_card(E, xm + 0.3, b + 0.6, VW - M_, 'PRESEPI VIVENTI', hx('#3A78E0'), elenco(U['presepi'], xm + 0.3, VW - M_, k, hx('#3A78E0')), k)
    return a, b


FOOT = 3.9                                            # altezza piede


def right_elements():
    E = []
    # testata
    E += logo_colorato(M_ + 3.1, 4.75, 6.3)
    t = 'LA FABBRICA DEI SOGNI'
    s = fit(t, F_BOLD, VW - M_ - 7.4 - M_, 2.5)
    E.append(Text(M_ + 7.4, 1.7 + s * CAP, t, F_BOLD, s, WHITE))
    st = 'IL NATALE DI MARSALA · FINO AL 6 GENNAIO 2027'
    s2 = fit(st, F_SEMI, VW - M_ - 7.4 - M_, 1.05)
    E.append(Text(M_ + 7.4, 1.7 + s * CAP + 0.6 + s2 * CAP, st, F_SEMI, s2, SUB, spacing=0.03))
    rb0, rb1 = 6.1, 7.8
    E.append(RRect(M_ + 7.4, rb0, VW - M_, rb1, 0.85, RED, stroke=WHITE, sw=0.2))
    rt = 'IL PROGRAMMA DAL ' + U['dal']
    s3 = fit(rt, F_BOLD, VW - M_ - 7.4 - M_ - 2.0, 1.1)
    E.append(Text((M_ + 7.4 + VW - M_) / 2, (rb0 + rb1) / 2 + s3 * CAP / 2, rt, F_BOLD, s3, WHITE, align='c', spacing=0.08))
    # contenuti: scala massima che sta sopra al piede, colonne bilanciate
    lim = VH - M_ - FOOT - 0.7
    best = None
    for split in range(2, len(U['days'])):
        lo, hi = 0.4, 1.3
        for _ in range(18):
            k = (lo + hi) / 2
            if max(right_content([], k, split)) <= lim: lo = k
            else: hi = k
        if best is None or lo > best[0]: best = (lo, split)
    k, split = best
    right_content(E, k, split)
    # piede: stemma, invito, QR
    fy0, fy1 = VH - M_ - FOOT, VH - M_
    E.append(RRect(M_, fy0, VW - M_, fy1, 0.9, WHITE, shadow=False))
    sw_ = 2.2
    while True:                                            # stemma + didascalia entro il piede
        cw = sw_ * 1.75
        _, sh = stemma(0, 0, sw_, cap_w=cw, gap=0.15)
        if sh <= FOOT - 0.7: break
        sw_ *= 0.97
    E += stemma(M_ + 0.8 + (cw - sw_) / 2, (fy0 + fy1) / 2 - sh / 2, sw_, cap_w=cw, gap=0.15)[0]
    qs = FOOT - 0.9
    qx1 = VW - M_ - 0.45
    E.append(PdfPage((qx1 - qs, fy0 + 0.45, qx1, fy0 + 0.45 + qs), fitz.open(BANNER), 0, clip=QR_CLIP))
    tx0 = M_ + 0.8 + cw + 0.9; tx1 = qx1 - qs - 0.7
    l1 = 'IL PROGRAMMA COMPLETO, GIORNO PER GIORNO'
    URL = 'lafabbricadeisogni.eventicomunemarsala.it'
    s1 = fit(l1, F_BOLD, tx1 - tx0, 1.3); s2 = fit(URL, F_SEMI, tx1 - tx0, 1.25)
    cy = (fy0 + fy1) / 2
    E.append(Text(tx0, cy - 0.3, l1, F_BOLD, s1, RED))
    E.append(Text(tx0, cy + 0.35 + s2 * CAP, URL, F_SEMI, s2, GREEN))
    return E, k, split


def sky(E, px):
    w, h = int(round((VW + 2 * VB) * px)), int(round((VH + 2 * VB) * px))
    yy, xx = np.mgrid[0:h // 8, 0:w // 8].astype(np.float32)
    lw, lh = w // 8, h // 8
    rr = np.sqrt(((xx - lw * 0.55) / (lw * 0.75)) ** 2 + ((yy - lh * 0.35) / (lh * 0.7)) ** 2)
    t = np.clip(rr, 0, 1)[..., None] ** 1.3
    c0 = np.array([0x3A, 0x4A, 0x9A], np.float32); c1 = np.array([0x13, 0x19, 0x3D], np.float32)
    out = np.clip(cv2.resize(c0 * (1 - t) + c1 * t, (w, h), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.uint8)
    boxes = [((r.b[0] + VB) * px, (r.b[1] + VB) * px, (r.b[2] + VB) * px, (r.b[3] + VB) * px)
             for r in E if isinstance(r, RRect)]
    boxes.append((0, 0, (M_ + VB + 7.4 + 30) * px, (VB + 6.0) * px))
    rng = np.random.default_rng(20)
    for _ in range(int(VW * VH * 0.12)):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if any(b[0] - 8 <= x <= b[2] + 8 and b[1] - 8 <= y <= b[3] + 8 for b in boxes):
            continue
        rad = rng.choice([0.05, 0.07, 0.1, 0.14], p=[0.5, 0.3, 0.15, 0.05]) * px
        col = (255, 255, 255) if rng.random() < 0.75 else (255, 214, 110)
        bg = out[int(y), int(x)].astype(np.float32)
        halo = tuple(float(v) for v in 0.45 * np.array(col, np.float32) + 0.55 * bg)
        cv2.circle(out, (int(x * 16), int(y * 16)), max(1, int(rad * 2.6 * 16)), halo, -1, cv2.LINE_AA, shift=4)
        cv2.circle(out, (int(x * 16), int(y * 16)), max(1, int(rad * 16)), col, -1, cv2.LINE_AA, shift=4)
    return PI.fromarray(out)


def right_page():
    """documento con la pagina virtuale (con abbondanza VB) della metà destra, CMYK"""
    scene.BLEED = VB; render2.BLEED = VB
    E, k, split = right_elements()
    px = 400 / 2.54 / VS                                       # 400 ppi alla misura finale
    bg = cmyk_jpeg(sky(E, px), 94)
    render.cmykify(E)
    doc = fitz.open(); page = doc.new_page(width=(VW + 2 * VB) * PT, height=(VH + 2 * VB) * PT)
    page.insert_image(page.rect, stream=bg)
    for e in E:
        if getattr(e, 'shadow', False):
            draw_shadow(page, e, render.to_cmyk)
        e.draw(page, None)
    return doc, k, split


# ================================================================== montaggio
FDS_TIMBRO = (8.90, 3.58, 1.85)       # centro x, y e diametro dell'anello (cm, rifilo): a destra dell'albero, sotto i loghi

def build(uscita, M, out):
    global U
    U = USCITE[uscita]
    left_img, lrect, logos, boxes = left_panel(M) if U['left'] == 'albero' else left_poster(M, U['left'])
    rdoc, k, split = right_page()
    doc = fitz.open(); page = doc.new_page(width=PW_ * PT, height=PH_ * PT)
    page.insert_image(R(*lrect), pixmap=left_img, keep_proportion=False)
    for pm, r in logos:
        page.insert_image(R(*r), pixmap=pm, keep_proportion=False)
    if U['left'] == 'albero':                                          # logo FdS vettoriale (CMYK nativo), senza disco
        cx, cy, d = FDS_TIMBRO
        S = d / (2 * LOGO_R)
        page.show_pdf_page(R(cx - S / 2, cy - S / 2, cx + S / 2, cy + S / 2), fitz.open(DECL), 0)
    rp = rdoc[0]
    clip = fitz.Rect(VB * PT, 0, rp.rect.width, rp.rect.height)        # senza l'abbondanza a sinistra
    page.show_pdf_page(R(HALF, -BL, TW + BL, TH + BL), rdoc, 0, clip=clip, keep_proportion=False)
    page.set_bleedbox(page.rect)
    page.set_trimbox(R(0, 0, TW, TH))
    icc = open(render.FOGRA, 'rb').read()
    x = doc.get_new_xref(); doc.update_object(x, '<< /N 4 >>'); doc.update_stream(x, icc)
    oi = doc.get_new_xref()
    doc.update_object(oi, '<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (FOGRA39) '
                          '/RegistryName (http://www.color.org) /Info (Coated FOGRA39 \\(ISO 12647-2:2004\\)) '
                          '/DestOutputProfile %d 0 R >>' % x)
    doc.xref_set_key(doc.pdf_catalog(), 'OutputIntents', '[%d 0 R]' % oi)
    for x in range(1, doc.xref_length()):                 # immagini già in FOGRA39: niente profilo generico di MuPDF
        if doc.xref_get_key(x, 'Subtype')[1] != '/Image': continue
        t, v = doc.xref_get_key(x, 'ColorSpace')
        if t == 'xref':
            o = doc.xref_object(int(v.split()[0]), compressed=True)
            m = re.search(r'/ICCBased (\d+) 0 R', o)
            if m and doc.xref_get_key(int(m.group(1)), 'N')[1] == '4':
                doc.xref_set_key(x, 'ColorSpace', '/DeviceCMYK')
    n = fix_smask.fix(doc)
    doc.set_metadata({'title': U['title'],
                      'author': 'Clickoso', 'creator': 'La Fabbrica dei Sogni · Marsala 2026'})
    doc.save(out, garbage=3, deflate=True); doc.close()
    print('ok', out, 'scala programma', round(k, 3), 'colonne', split, 'smask', n, 'loghi', boxes)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3])
