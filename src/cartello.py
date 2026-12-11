# Cartello di affissione 145x96 — versione informativa (brief call 4/12/2026)
# Dati dal programma pubblicato su lafabbricadeisogni.eventicomunemarsala.it (lettura del 4/12/2026)
import re
from scene import *
from compose import MED, DECL, BANNER
from branding import logo_colorato, stemma

QR_CLIP = fitz.Rect(454.2, 5028.36, 1167.72, 5741.88)
STEMMA_CLIP = fitz.Rect(1270.6, 5014.84, 1505.56, 5388.52)   # stemma Città di Marsala (vettoriale, dal banner)
TAN = hx('#E3D3C0')
SUB = hx('#FFD9A0')


def wrap(text, font, size, width):
    words = text.split(' '); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if tw(t, font, size) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(text, font, width, maxs=99):
    return min(maxs, width / tw(text, font, 1.0))


# ------------------------------------------------------------------ contenuti
REGNI = [  # chiave, luogo, testo
    ('SALINIA', 'Corte Palazzo Municipale',
     'Il sale diventa neve. Letture e racconti di Natale il 24 e il 27 dicembre e il 5 gennaio.'),
    ('REGALI', 'Ex chiesa di San Giovannello · Palazzo Fici',
     'Il mercato dei giovani artigiani e gli Amici del Terzo Mondo.'),
    ('DOLCEZZE', 'Complesso monumentale San Pietro',
     'Dolci tipici e di Natale: 8, 13, 19, 20, 26 e 27 dicembre, 2 e 3 gennaio. 11 e 12 dicembre «Sicilia che piace»; 20 dicembre l’albero di cassata da record.'),
    ('GIOCHI', 'Complesso monumentale San Pietro',
     'Gonfiabili e giochi ogni sabato e domenica, dall’8 dicembre al 3 gennaio.'),
    ('SCHERMO', 'San Pietro · sala conferenze',
     'Dall’8 dicembre al 3 gennaio, tutte le domeniche alle 17:00: film di Natale con animazione teatrale (8, 13, 20 e 27 dicembre, 3 gennaio).'),
    ('STORIE', 'San Pietro e contrade',
     'Letture, racconti e laboratori creativi per bambini dall’11 al 30 dicembre.'),
    ('NOTE', 'Piazza del Carmine · Ex chiesa dell’Itriella',
     'Note sotto le stelle: 26 dicembre in Piazza del Carmine; 29 e 30 dicembre.\n1 e 4 gennaio all’Ex chiesa dell’Itriella.'),
    ('PRESEPI', 'Centro città e contrade',
     'Mostra dei presepi alla chiesa di Sant’Antonino (dall’8 dicembre al 6 gennaio) e concorso «Il presepe più bello» al Punto di informazione turistica, Via XI Maggio 102 (dal 22 dicembre al 6 gennaio). Presepi viventi: Santuario S. Padre delle Perriere (5 e 6 dicembre); Grotta della chiesa di Santa Venera (dal 18 al 22 dicembre); Borgo di Gravano, C.da Paolini (dal 26 al 29 dicembre e dal 2 al 6 gennaio); Ciavolo (26 e 27 dicembre, 2, 3, 5 e 6 gennaio).'),
]

PALCO = [
    ('MAR 8 DIC', 'Apertura ufficiale della Fabbrica dei Sogni, accensione dell’albero di Natale e del video mapping. Premiazione del nonno/a dell’anno'),
    ('SAB 12 DIC', 'Ninnananne siciliane, omaggio a Rosa Balistreri - I.C. Sirtori. La magia del Natale, Cosplay e Disney Show'),
    ('GIO 17 DIC', 'Concerto di Natale delle scuole - I.C. Sturzo-Asta'),
    ('22-23 DIC', 'Natale Eclettico: animazione per bambini e spettacoli serali'),
    ('DOM 27 DIC', 'Vivo coi sogni appesi - Vieni nel mio cuore, Ultimo Tribute Band'),
    ('MER 30 DIC', 'Il Natale che ci unisce - ANFFAS: corteo, musica e tombola'),
    ('GIO 31 DIC', 'Una notte di festa per salutare il 2027: Mario Venuti in concerto con I Musicanti. Aprono i musicisti del territorio, a seguire DJ set. Presenta Vittoria Abbenante'),
    ('DOM 3 GEN', 'Natale in Musical - Nomea'),
]
PALCO_NOTE = 'E il 6 gennaio la Befana scende da Palazzo VII Aprile.'

TEATRI = [
    ('SAB 12 DIC', 'Musica dell’Anima - Circolo MCL Fermenti APS, Teatro E. Sollima'),
    ('LUN 21 DIC', 'Concerto di Natale - I.C. De Gasperi, Teatro Impero'),
    ('MER 23 DIC', 'Concerto di Natale Symphony Orchestra - MeMA, Teatro Impero'),
    ('DOM 27 DIC', 'Così celeste - Carpe Diem, Teatro Impero'),
    ('DOM 27 DIC', 'Amurispina - Musica&Arte, Teatro E. Sollima'),
    ('LUN 28 DIC', 'Concerto gospel Deborah Moncrief & New Millennium Gospel Singers - MeMA, Teatro Impero'),
    ('DOM 3 GEN', 'Concerto di Capodanno - Ass. L. van Beethoven, Teatro Impero'),
]

TUTTI = [
    ('Officina dei Regali', 'Ex chiesa di San Giovannello, dal 18 al 24 dicembre. Palazzo Fici, dal 12 al 22 dicembre'),
    ('Mostra dei presepi', 'Chiesa di Sant’Antonino, dall’8 dicembre al 6 gennaio'),
    ('Concorso il presepe più bello', 'Ufficio di Informazione Turistica, Via XI Maggio 102'),
    ('Il Carretto dei Sogni', 'Via Garibaldi'),
    ('Cassetta della posta della Gentilezza', 'Ingresso Palazzo Municipale'),
]
WEEKEND = [
    ('Flash mob', 'Scuole di danza, ginnastica artistica e ritmica'),
    ('Artisti di strada', '8, 13 e 17 dicembre'),
    ('Emozioni su due ruote', '13 dicembre: esposizioni in Via Roma, raduni in centro e allo Stadio'),
    ('Marsala si accende', 'Animazione dal 14 al 20 dicembre in Via Roma, Via Calogero Isgrò, Via XI Maggio, Largo Zerilli e Piazza Matteotti'),
    ('La Voce del Natale · Casella della Posta', '23 e 24 dicembre, Piazza Addolorata'),
    ('Christmas Edition: basket 3x3', '4 e 5 gennaio, Piazza della Vittoria'),
]
CANTIERE = [
    ('8-20 DIC', 'Il regalo solidale: raccolta doni'),
    ('11-23 DIC', 'Laboratori, incontri, letture e degustazioni'),
    ('DOM 13 DIC', 'Passeggiata a 6 zampe e sensibilizzazione su adozioni consapevoli e normative sulla sterilizzazione'),
]
CONTRADE = [
    ('Presepi viventi', 'S. Padre delle Perriere, Santa Venera, Gravano, Ciavolo'),
    ('I Sentieri del Natale', '5 e 6 dicembre, S. Padre delle Perriere'),
    ('Sweet Christmas al Puleo', '7 dicembre, Parrocchia Maria SS. delle Grazie al Puleo'),
    ('Natale in piazza', '13 dicembre, Piazza Fiera, Strasatti'),
    ('Natale in contrada', 'Dal 6 dicembre al 5 gennaio, Parco Sutana'),
    ('Il Natale nelle parrocchie', 'Concerti, tombole e feste in città e nelle contrade'),
]


# ------------------------------------------------------------------ componenti card
def card(E, x0, y0, x1, title, col, body_fn, sub=None):
    """card crema con testata colorata; body_fn(E, y) -> y finale. Ritorna y1."""
    th = 4.4 if sub is None else 6.2
    E0 = len(E)
    y = body_fn(E, y0 + th + 1.1)
    y1 = y + 0.9
    hdr = [RRect(x0, y0, x1, y1, 1.6, CREAM, stroke=WHITE, sw=0.3),
           RRect(x0, y0, x1, y0 + th, 1.6, col, shadow=False),
           RRect(x0, y0 + th - 1.6, x1, y0 + th, 0.01, col, shadow=False)]
    s = fit(title, F_BOLD, x1 - x0 - 2.4, 2.6)
    hdr.append(Text(x0 + 1.2, y0 + 1.0 + s * CAP, title, F_BOLD, s, WHITE))
    if sub:
        hdr.append(Text(x0 + 1.2, y0 + th - 0.95, sub, F_SEMI, 1.2, SUB, spacing=0.04))
    E[E0:E0] = hdr
    return y1


def dated_list(items, x0, x1, gut, k, col):
    def fn(E, y):
        for i, (d, t) in enumerate(items):
            ls = wrap(t, F_SEMI, 1.3 * k, x1 - x0 - gut - 1.2)
            yb = y + 1.3 * k * CAP
            E.append(Text(x0 + 1.2, yb, d, F_BOLD, 1.3 * k, col))
            for j, l in enumerate(ls):
                E.append(Text(x0 + gut, yb + j * 1.65 * k, l, F_SEMI, 1.3 * k, INK))
            y = yb + (len(ls) - 1) * 1.65 * k + 0.95 * k
            if i < len(items) - 1:
                E.append(Path([(x0 + 1.2, y - 0.38 * k), (x1 - 1.2, y - 0.38 * k)], stroke=TAN, sw=0.06, shadow=False))
                y += 0.25 * k
        return y
    return fn


def named_list(items, x0, x1, k, col, ncols=1):
    cw = (x1 - x0) / ncols
    def fn(E, y):
        for r in range(0, len(items), ncols):
            yend = y
            for c, (n, t) in enumerate(items[r:r + ncols]):
                cx = x0 + c * cw
                yb = y + 1.3 * k * CAP
                E.append(Circle((cx + 1.75, yb - 0.45 * k), 0.32 * k, col, shadow=False))
                E.append(Text(cx + 2.6, yb, n, F_BOLD, 1.3 * k, col))
                ls = wrap(t, F_SEMI, 1.2 * k, cw - 3.8)
                for j, l in enumerate(ls):
                    E.append(Text(cx + 2.6, yb + 1.55 * k + j * 1.5 * k, l, F_SEMI, 1.2 * k, INK))
                yend = max(yend, yb + 1.55 * k + (len(ls) - 1) * 1.5 * k + 0.85 * k)
            y = yend
        return y
    return fn


def para(text, x0, x1, k, col, lead=None):
    def fn(E, y):
        if lead:
            y += 1.3 * k * CAP
            E.append(Text(x0 + 1.2, y, lead, F_BOLD, 1.3 * k, col)); y += 0.5 * k
        for l in wrap(text, F_SEMI, 1.25 * k, x1 - x0 - 2.4):
            y += 1.25 * k * CAP
            E.append(Text(x0 + 1.2, y, l, F_SEMI, 1.25 * k, INK)); y += 0.6 * k
        return y
    return fn


# ------------------------------------------------------------------ colonne
def col_regni(E, x0, y0, x1, k):
    def fn(E, y):
        for i, (key, luogo, txt) in enumerate(REGNI):
            kk = K[key]; r = 2.55 * k
            mc = (x0 + 1.3 + r + 0.55, y + r + 0.65)
            E += medallion(mc, r, key, f'{MED}/med_{key}.png')
            tx = mc[0] + r + 1.4; w = x1 - 1.0 - tx
            yb = y + 0.35 + 1.75 * k * CAP
            name = f"{kk['l1']} {kk['l2']}"
            E.append(Text(tx, yb, name, F_BOLD, min(1.75 * k, fit(name, F_BOLD, w)), kk['col']))
            yb += 0.55 * k + 1.2 * k * CAP
            E.append(Text(tx, yb, luogo.upper(), F_BOLD, min(1.2 * k, fit(luogo.upper(), F_BOLD, w)), GREEN, spacing=0.03))
            lines = wrap(txt, F_REG, 1.18 * k, w)
            if '\n' in txt:                            # a capo forzato
                lines = [l for f in txt.split('\n') for l in wrap(f, F_REG, 1.18 * k, w)]
            elif len(lines) > 1 and key != 'PRESEPI':   # una frase per riga
                lines = [l for f in re.split(r'(?<=\.)\s+(?=[A-Z0-9«])', txt) for l in wrap(f, F_REG, 1.18 * k, w)]
            for l in lines:
                yb += 0.5 * k + 1.18 * k * CAP
                E.append(Text(tx, yb, l, F_REG, 1.18 * k, INK))
            y = max(yb, mc[1] + r + 0.4) + 0.75 * k
            if i < len(REGNI) - 1:
                E.append(Path([(x0 + 1.2, y - 0.35 * k), (x1 - 1.2, y - 0.35 * k)], stroke=TAN, sw=0.06, shadow=False,
                              dashes='[%.2f %.2f] 0' % (0.25 * PT, 0.25 * PT)))
        return y
    return card(E, x0, y0, x1, 'I REGNI DELLA FABBRICA: DOVE E QUANDO', RED, fn,
                sub='ENTRA, SCOPRI E VISITALI TUTTI')


def col_palco(E, x0, y0, x1, k):
    gut = 9.6 * k
    base = dated_list(PALCO, x0, x1, gut, k, RED)

    def fn(E, y):
        y = base(E, y)
        y += 0.3 + 1.2 * k * CAP
        E.append(Text(x0 + 1.2, y, PALCO_NOTE, F_BOLD, 1.2 * k, GREEN))
        return y + 0.2
    y = card(E, x0, y0, x1, 'IL PALCO DEI SOGNI', RED, fn, sub='PIAZZA DELLA REPUBBLICA')
    y += 1.4
    y = card(E, x0, y, x1, 'I TEATRI DEL NATALE', GREEN, dated_list(TEATRI, x0, x1, gut, k, GREEN),
             sub='TEATRO COMUNALE E. SOLLIMA · TEATRO IMPERO')
    return y


def col_info(E, x0, y0, x1, k):
    y = card(E, x0, y0, x1, 'TUTTI I GIORNI DALLE 17 ALLE 20', RED, named_list(TUTTI, x0, x1, k, RED, 3))
    y += 1.4
    y = card(E, x0, y, x1, 'LE MERAVIGLIE', hx('#E4108F'), named_list(WEEKEND, x0, x1, k, hx('#B00C6E'), 3))
    y += 1.4
    y = card(E, x0, y, x1, 'IL CANTIERE DEI SOGNI', hx('#F0612F'), dated_list(CANTIERE, x0, x1, 9.6 * k, k, hx('#C94A1E')),
             sub='HUB TURISTICO · MONUMENTO AI MILLE · MARSALA ON THE JOB')
    y += 1.4
    y = card(E, x0, y, x1, 'FUORI DAL CENTRO, NELLE CONTRADE', GREEN, named_list(CONTRADE, x0, x1, k, GREEN, 3))
    return y


def layout_cols(E):
    ya, yb = 30.0, 93.5
    cols = [(2.5, 47.0, col_regni), (48.5, 86.0, col_palco), (87.5, 142.5, col_info)]
    for x0, x1, f in cols:
        lo, hi = 0.5, 2.0
        for _ in range(18):                       # scala massima che sta nella colonna
            k = (lo + hi) / 2
            if f([], x0, ya, x1, k) <= yb: lo = k
            else: hi = k
        sub = []; yend = f(sub, x0, ya, x1, lo); E += sub
        print(f.__name__, 'scala', round(lo, 2), 'fondo', round(yend, 1))


def build():
    E = []
    decl = fitz.open(DECL); banner = fitz.open(BANNER)

    # ---------------- TESTATA
    hx0, hy0, hx1, hy1 = 2.5, 2.5, 103.0, 28.5
    E.append(RRect(hx0, hy0, hx1, hy1, 2.0, RED, stroke=WHITE, sw=0.3))
    hcy = (hy0 + hy1) / 2
    ld = hy1 - hy0 - 2.0                                   # logo colorato su disco bianco
    E += logo_colorato(hx0 + 1.0 + ld / 2, hcy, ld)
    # stemma della Città di Marsala (didascalia grande) su riquadro bianco a destra
    cap_w = 11.6; st_w = 9.0; pw = cap_w + 1.8
    st_E, st_h = stemma(0, 0, st_w, cap_w=cap_w)
    px1 = hx1 - 1.2; px0 = px1 - pw; py0 = hcy - st_h / 2 - 0.9
    E.append(RRect(px0, py0, px1, hcy + st_h / 2 + 0.9, 1.2, WHITE, shadow=False))
    st_E, _ = stemma((px0 + px1) / 2 - st_w / 2, py0 + 0.9, st_w, cap_w=cap_w)
    E += st_E
    tx0, tx1 = hx0 + 1.0 + ld + 1.8, px0 - 1.8; W_ = tx1 - tx0; cx = (tx0 + tx1) / 2
    L = [('OLTRE 100 APPUNTAMENTI', F_BOLD, fit('OLTRE 100 APPUNTAMENTI', F_BOLD, W_), WHITE, 0),
         ('DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027', F_BOLD, fit('DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027', F_BOLD, W_ * 0.78), WHITE, 0.03),
         ('DENTRO E FUORI LA FABBRICA DEI SOGNI: IN CENTRO CITTÀ E NELLE CONTRADE', F_SEMI,
          fit('DENTRO E FUORI LA FABBRICA DEI SOGNI: IN CENTRO CITTÀ E NELLE CONTRADE', F_SEMI, W_ * 0.97), SUB, 0)]
    gaps = [1.7, 1.4]
    Ht = sum(l[2] * CAP for l in L) + sum(gaps)
    y = (hy0 + hy1) / 2 - Ht / 2
    for i, (t, f, s, c, sp) in enumerate(L):
        y += s * CAP
        E.append(Text(cx, y, t, f, s, c, align='c', spacing=sp))
        if i < 2:
            y += gaps[i]

    # ---------------- QR + CTA
    qx0, qy0, qx1, qy1 = 104.5, 2.5, 142.5, 28.5
    E.append(RRect(qx0, qy0, qx1, qy1, 2.0, WHITE, stroke=RED, sw=0.55))
    qs = qy1 - qy0 - 4.2
    E.append(PdfPage((qx0 + 1.8, qy0 + 2.1, qx0 + 1.8 + qs, qy0 + 2.1 + qs), banner, 0, clip=QR_CLIP))
    cx0 = qx0 + 1.8 + qs + 1.3; cw = qx1 - 1.3 - cx0
    cta = [('INQUADRA', RED), ('IL QR CODE', RED), ('E SCOPRI', GREEN), ('IL PROGRAMMA', GREEN),
           ('COMPLETO', GREEN), ('GIORNO PER', GREEN), ('GIORNO', GREEN)]
    s1 = min(fit('INQUADRA', F_BOLD, cw), fit('IL QR CODE', F_BOLD, cw))
    s2 = min(fit(t, F_BOLD, cw) for t, _ in cta[2:])
    szs = [s1, s1] + [s2] * 5
    Hc = sum(s * CAP for s in szs) + 6 * 0.55 + 0.6
    y = (qy0 + qy1) / 2 - Hc / 2
    for i, ((t, c), s) in enumerate(zip(cta, szs)):
        y += s * CAP
        E.append(Text(cx0, y, t, F_BOLD, s, c))
        y += 0.55 + (0.6 if i == 1 else 0)

    # ---------------- COLONNE (ogni colonna alla scala massima che riempie l'altezza)
    layout_cols(E)
    return E
