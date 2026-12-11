# Locandina promozionale WhatsApp (9:16, 1080x1920) per l'apertura dell'8 dicembre.
# Solo promozione: data, ora e luogo di ritrovo, senza il dettaglio degli eventi interni.
# Dati: schede evento sul sito lafabbricadeisogni.eventicomunemarsala.it (lettura del 7/12/2026)
# uso: python3 opening.py <file.png> [versione]   (versioni: ritrovo, piazza)
import sys
import social as SO
from cartello import fit, SUB
from scene import *
from branding import logo_colorato, stemma

SW = SO.SW
SH = SO.SH = SW * 16 / 9                 # 9:16

TITOLO = ['APERTURA', 'UFFICIALE']
DATA = 'MARTEDÌ 8 DICEMBRE'
# orari dell'8 dicembre: 18:00 Porta Mazara (Albero dei Desideri, nome confermato il 7/12), 18:30 Piazza della Repubblica (Loggia)
VERSIONI = {
    # il ritrovo e il percorso verso la piazza
    'ritrovo': dict(ORA='DALLE ORE 18:00', LUOGO=['DA PORTA MAZARA', 'A PIAZZA DELLA REPUBBLICA'], NOTA=[]),
    # immagine singola: in evidenza l'accensione in piazza, sotto più piccolo l'appuntamento a Porta Mazara
    'piazza': dict(ORA='ORE 18:30', LUOGO=['ACCENSIONE DELLE LUCI', 'IN PIAZZA DELLA REPUBBLICA'],
                   NOTA=['ALLE 18:00 A PORTA MAZARA', 'SI ACCENDE L’ALBERO DEI DESIDERI']),
}
PERIODO = ['IL NATALE DI MARSALA', 'DALL’8 DICEMBRE 2026 AL 6 GENNAIO 2027']


def build(E, k=1.0, versione='ritrovo'):
    V = VERSIONI[versione]; ORA, LUOGO, NOTA = V['ORA'], V['LUOGO'], V['NOTA']
    cx, w = SW / 2, SW - 5.0
    # logo grande
    d = 22.0 * k
    E += logo_colorato(cx, 3.0 + d / 2, d)
    y = 3.0 + d + 1.6
    # titolo
    s = fit(TITOLO[1], F_BOLD, w * 0.92 * k)
    for t in TITOLO:
        y += s * CAP
        E.append(Text(cx, y, t, F_BOLD, s, WHITE, align='c', spacing=0.02))
        y += 0.9 * k
    for dx in (-1, 1):                                       # stelline ai lati del titolo
        E.append(sparkle((cx + dx * (tw(TITOLO[1], F_BOLD, s) / 2 + 1.9), y - s * CAP * 1.55), 0.9, SUB))
        E.append(sparkle((cx + dx * (tw(TITOLO[1], F_BOLD, s) / 2 + 1.0), y - s * CAP * 0.55), 0.5, WHITE))
    # data
    y += 1.0 * k
    sd = fit(DATA, F_BOLD, w * 0.88 * k)
    y += sd * CAP
    E.append(Text(cx, y, DATA, F_BOLD, sd, SUB, align='c', spacing=0.03))
    # pannello ora e luogo
    py0 = y + 2.0
    so = 3.6 * k; sl = min(fit(t, F_BOLD, w - 4.0, 2.3 * k) for t in LUOGO)
    sn = min([fit(t, F_SEMI, w - 4.0, 1.75 * k) for t in NOTA] or [0]); n = len(NOTA)
    py1 = py0 + 1.6 + so * CAP + 1.3 + 2 * sl * CAP + 0.75 + 1.7
    if n: py1 += 1.1 + n * sn * CAP + (n - 1) * 0.6
    E.append(RRect(2.5, py0, SW - 2.5, py1, 1.8, RED, stroke=WHITE, sw=0.3))
    yy = py0 + 1.6 + so * CAP
    E.append(Text(cx, yy, ORA, F_BOLD, so, WHITE, align='c', spacing=0.03))
    yy += 1.3
    for t in LUOGO:
        yy += sl * CAP
        E.append(Text(cx, yy, t, F_BOLD, sl, SUB, align='c', spacing=0.04)); yy += 0.75
    yy += 0.35
    for t in NOTA:                                           # appuntamento secondario, più piccolo
        yy += sn * CAP
        E.append(Text(cx, yy, t, F_SEMI, sn, WHITE, align='c', spacing=0.04)); yy += 0.6
    # periodo dell'evento
    y = py1 + 2.2
    s1 = fit(PERIODO[0], F_BOLD, w * 0.6); s2 = fit(PERIODO[1], F_SEMI, w * 0.82)
    y += s1 * CAP
    E.append(Text(cx, y, PERIODO[0], F_BOLD, s1, WHITE, align='c', spacing=0.04))
    y += 0.8 + s2 * CAP
    E.append(Text(cx, y, PERIODO[1], F_SEMI, s2, WHITE, align='c', spacing=0.03))
    # piede: stemma + link
    st_w, cap_w = 3.2, 5.8
    _, st_h = stemma(0, 0, st_w, cap_w=cap_w, gap=0.3)
    bx0, by1 = 2.5, SH - 2.4; bx1, by0 = bx0 + cap_w + 1.4, by1 - st_h - 1.1
    E.append(RRect(bx0, by0, bx1, by1, 1.0, WHITE, shadow=False))
    E += stemma((bx0 + bx1) / 2 - st_w / 2, by0 + 0.55, st_w, cap_w=cap_w, gap=0.3)[0]
    fx1 = SW - 2.5; cy = (by0 + by1) / 2
    sb = fit(SO.URL, F_SEMI, fx1 - bx1 - 1.6, 1.2)
    E.append(Text(fx1, cy - 0.35, 'TUTTO IL PROGRAMMA SU', F_SEMI, 1.15, SUB, align='r', spacing=0.05))
    E.append(Text(fx1, cy + 0.45 + sb * CAP, SO.URL, F_SEMI, sb, WHITE, align='r'))
    return by0 - y


if __name__ == '__main__':
    versione = sys.argv[2] if len(sys.argv) > 2 else 'ritrovo'
    lo, hi = 0.4, 1.0
    for _ in range(18):
        k = (lo + hi) / 2
        if build([], k, versione) >= 2.0: lo = k
        else: hi = k
    E = []
    free = build(E, lo, versione)
    print('scala', round(lo, 3))
    print('spazio libero sopra il piede', round(free, 2), SO.render(E, sys.argv[1], 8))
