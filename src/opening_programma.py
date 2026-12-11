# Locandina WhatsApp (9:16, 1080x1920) per l'apertura dell'8 dicembre, con il programma del pomeriggio.
# La versione solo promozionale è opening.py.
# Dati: schede evento sul sito lafabbricadeisogni.eventicomunemarsala.it (lettura del 7/12/2026)
# Orari aggiornati il 7/12/2026: 18:00 Porta Mazara, 18:30 Piazza della Repubblica (prima 17:30 e 18:00)
# uso: python3 opening_programma.py <file.png>
import sys
import social as SO
from cartello import fit, wrap, SUB
from scene import *
from branding import logo_colorato, stemma

SW = SO.SW
SH = SO.SH = SW * 16 / 9                 # 9:16

ACCENSIONE = ('18:00', 'PORTA MAZARA', 'Accensione dell’Albero dei Desideri',
              'L’albero è decorato con le stelle realizzate dai bambini dei nidi comunali insieme a genitori e nonni. '
              'Dopo l’accensione un trampoliere guida grandi e piccini verso Piazza della Repubblica.')
APERTURA = ('18:30', 'PIAZZA DELLA REPUBBLICA (LOGGIA)', 'Apertura ufficiale della Fabbrica dei Sogni',
            ['Saluti istituzionali',
             'Accensione dell’albero di Natale e videomapping',
             'Spettacolo di giocoleria e Babbi Natale acrobatici',
             'Premiazione del Nonno o della Nonna dell’anno',
             'Coro dell’I.C. «De Gasperi – De Vita»',
             'Presenta Vittoria Abbenante'])
INOLTRE = [('17:00', 'Lo Schermo Incantato: «Il figlio di Babbo Natale», Complesso San Pietro'),
           ('18:00', 'Flash mob delle scuole di danza da Palazzo VII Aprile verso Via Garibaldi')]


def hcard(E, x0, y0, x1, k, col, ora, luogo, body_fn):
    """card crema con testata colorata: ora grande + luogo"""
    so, sl = 3.2 * k, 1.5 * k
    so_y = y0 + 1.0 + so * CAP
    th = so_y + 0.75 * k + sl * CAP + 1.0 - y0
    E0 = len(E)
    y = body_fn(E, y0 + th + 1.1 * k)
    y1 = y + 1.0 * k
    hdr = [RRect(x0, y0, x1, y1, 1.6, CREAM, stroke=WHITE, sw=0.3),
           RRect(x0, y0, x1, y0 + th, 1.6, col, shadow=False),
           RRect(x0, y0 + th - 1.6, x1, y0 + th, 0.01, col, shadow=False),
           Text(x0 + 1.4, so_y, 'ORE ' + ora, F_BOLD, so, WHITE, spacing=0.02),
           Text(x0 + 1.4, so_y + 0.75 * k + sl * CAP, luogo, F_BOLD, min(sl, fit(luogo, F_BOLD, x1 - x0 - 2.8)), SUB,
                spacing=0.04)]
    E[E0:E0] = hdr
    return y1


def body_text(nome, testo, x0, x1, k, col):
    def fn(E, y):
        w = x1 - x0 - 2.8
        for l in wrap(nome, F_BOLD, 2.0 * k, w):
            y += 2.0 * k * CAP
            E.append(Text(x0 + 1.4, y, l, F_BOLD, 2.0 * k, col)); y += 0.55 * k
        y += 0.35 * k
        for l in wrap(testo, F_SEMI, 1.45 * k, w):
            y += 1.45 * k * CAP
            E.append(Text(x0 + 1.4, y, l, F_SEMI, 1.45 * k, INK)); y += 0.6 * k
        return y - 0.6 * k
    return fn


def body_bullets(nome, voci, x0, x1, k, col):
    def fn(E, y):
        w = x1 - x0 - 2.8
        for l in wrap(nome, F_BOLD, 2.0 * k, w):
            y += 2.0 * k * CAP
            E.append(Text(x0 + 1.4, y, l, F_BOLD, 2.0 * k, col)); y += 0.55 * k
        y += 0.35 * k
        for v in voci:
            for j, l in enumerate(wrap(v, F_SEMI, 1.45 * k, w - 1.4)):
                y += 1.45 * k * CAP
                if j == 0:
                    E.append(Circle((x0 + 1.75, y - 0.5 * k), 0.3 * k, col, shadow=False))
                E.append(Text(x0 + 2.8, y, l, F_SEMI, 1.45 * k, INK)); y += 0.6 * k
            y += 0.2 * k
        return y - 0.8 * k
    return fn


def contenuto(E, x0, y0, x1, k):
    o, l, n, t = ACCENSIONE
    y = hcard(E, x0, y0, x1, k, GREEN, o, l, body_text(n, t, x0, x1, k, GREEN))
    y += 1.4
    o, l, n, v = APERTURA
    y = hcard(E, x0, y, x1, k, RED, o, l, body_bullets(n, v, x0, x1, k, RED))
    # nello stesso pomeriggio (su cielo)
    y += 2.2 * k
    s = 1.55 * k
    y += s * CAP
    E.append(Text(x0 + 0.2, y, 'NELLO STESSO POMERIGGIO', F_BOLD, s, SUB, spacing=0.05))
    y += 0.5 * k
    for ora, txt in INOLTRE:
        ls = wrap(txt, F_SEMI, 1.4 * k, x1 - x0 - 5.2 * k)
        y += 0.45 * k + 1.4 * k * CAP
        E.append(Text(x0 + 0.2, y, ora, F_BOLD, 1.4 * k, WHITE))
        for j, li in enumerate(ls):
            E.append(Text(x0 + 0.2 + 5.0 * k, y + j * 1.85 * k, li, F_SEMI, 1.4 * k, WHITE))
        y += (len(ls) - 1) * 1.85 * k
    return y


def build(E):
    # testata
    E += logo_colorato(SW / 2, 8.0, 11.6)
    w = SW - 4.4
    t1 = 'APERTURA UFFICIALE'
    s1 = fit(t1, F_BOLD, w * 0.9)
    y = 15.4 + s1 * CAP
    E.append(Text(SW / 2, y, t1, F_BOLD, s1, WHITE, align='c'))
    t2 = 'MARTEDÌ 8 DICEMBRE 2026 · DALLE 18:00'
    s2 = fit(t2, F_BOLD, w * 0.84)
    y += 1.1 + s2 * CAP
    E.append(Text(SW / 2, y, t2, F_BOLD, s2, SUB, align='c', spacing=0.03))
    top = y + 1.8
    # piede: stemma + link
    st_w, cap_w = 3.2, 5.8
    _, st_h = stemma(0, 0, st_w, cap_w=cap_w, gap=0.3)
    bx0, by1 = 2.2, SH - 2.2; bx1, by0 = bx0 + cap_w + 1.4, by1 - st_h - 1.1
    E.append(RRect(bx0, by0, bx1, by1, 1.0, WHITE, shadow=False))
    E += stemma((bx0 + bx1) / 2 - st_w / 2, by0 + 0.55, st_w, cap_w=cap_w, gap=0.3)[0]
    fx0, fx1 = bx1 + 1.6, SW - 2.2
    cy = (by0 + by1) / 2
    a = 'DALL’8 DICEMBRE AL 6 GENNAIO'
    sa = fit(a, F_BOLD, fx1 - fx0, 1.9)
    E.append(Text(fx1, cy - 0.5, a, F_BOLD, sa, WHITE, align='r', spacing=0.02))
    b = 'PROGRAMMA COMPLETO SU'
    sb = fit(SO.URL, F_SEMI, fx1 - fx0, 1.15)
    E.append(Text(fx1, cy + 0.45 + 1.15 * CAP, b, F_SEMI, min(1.15, sb * 1.1), SUB, align='r', spacing=0.04))
    E.append(Text(fx1, cy + 0.45 + 1.15 * CAP + 0.55 + sb * CAP, SO.URL, F_SEMI, sb, WHITE, align='r'))
    bot = by0 - 1.6
    # contenuto scalato per stare tra testata e piede
    x0, x1 = 2.2, SW - 2.2
    lo, hi = 0.5, 1.3
    for _ in range(18):
        k = (lo + hi) / 2
        if contenuto([], x0, top, x1, k) <= bot: lo = k
        else: hi = k
    h = contenuto([], x0, top, x1, lo) - top
    contenuto(E, x0, top + (bot - top - h) / 2, x1, lo)
    return lo


if __name__ == '__main__':
    E = []
    k = build(E)
    print('scala', round(k, 3), SO.render(E, sys.argv[1], 8))
