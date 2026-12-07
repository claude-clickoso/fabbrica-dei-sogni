# Composizione mappa "villaggio di Natale" sul ritaglio delle attrazioni
from scene import *
from compose import compass, MED, DECL, BANNER
import village, vec, streets


def halo(key, col, w=1.5):
    pts = AREA[key] + [AREA[key][0]]
    return [Path(pts, stroke=GOLD, sw=w, close=True, shadow=False)]


def name_pill(cx, top, key, e1=1.45, e2=2.05):
    k = K[key]
    return pill_text(cx, top, [(k['l1'], F_BOLD, e1), (k['l2'], F_BOLD, e2)], k['col'])


def place_pill(cx, top, text):
    pp, pb = pill_text(cx, top, [(text, F_BOLD, 1.25)], CREAM, txtcol=GREEN, pad=0.6)
    pp[0].stroke = GREEN; pp[0].sw = 0.1
    return pp, pb


def build(cmyk=True):
    E = []
    decl = fitz.open(DECL); banner = fitz.open(BANNER)
    scene = village.build()
    E.append(vec.VillageBase(scene))
    E.append(vec.Sky(cmyk=cmyk))
    E.append(vec.Rim())
    E.append(vec.VillageBase(village.build_forest(), ground=False))
    # lucine lungo Via XI Maggio (entrambi i lati) e sulla strada nord
    cass = streets.STREETS[0][0]
    E.append(vec.Garland(cass, off=(0, -13), span=95, sag=8))
    E.append(vec.Garland(cass, off=(0, 13), span=95, sag=8))
    E.append(vec.Garland(streets.STREETS[1][0], off=(0, -11), span=95, sag=7))

    # ---------------- aree dei regni: alone dorato + contorno colorato
    cy = src2cm(0, 1150)[1]
    for i, key in enumerate(['DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE']):
        x = src2cm(1530 + i * 66, 0)[0]
        E += badge((x, cy), 1.05, K[key]['n'], K[key]['col'], ring=0.16)

    # ---------------- HEADER
    hx0, hy0, hx1, hy1 = 2.5, 2.5, 38.5, 31.6
    E.append(RRect(hx0, hy0, hx1, hy1, 2.0, RED, stroke=WHITE, sw=0.3))
    E.append(PdfPage((hx0 + 9.4, hy0 + 0.7, hx1 - 9.4, hy0 + 0.7 + 17.2), decl, 1))
    cx = (hx0 + hx1) / 2
    E.append(Text(cx, 24.0, 'LA MAPPA DEI REGNI', F_BOLD, 4.1, WHITE, align='c'))
    E.append(Text(cx, 27.3, 'LA FABBRICA DEI SOGNI · MARSALA 2026', F_SEMI, 1.42, WHITE, align='c', spacing=0.12))
    E.append(Text(cx, 30.0, '8 DICEMBRE 2026 – 6 GENNAIO 2027', F_SEMI, 1.42, hx('#FFD9A0'), align='c', spacing=0.12))

    # ---------------- 02 REGALI (San Giovannello)
    t = AREA['REGALI']; ax = (t[0][0] + t[1][0]) / 2
    mc, mr = (ax, 8.6), 4.9
    E += medallion(mc, mr, 'REGALI', f'{MED}/med_REGALI.png')
    p, b = name_pill(mc[0], mc[1] + mr - 0.2, 'REGALI', 1.55, 2.2)
    E += [Path([(mc[0], b[3] - 0.1), (mc[0], t[0][1] - 0.45)], stroke=WHITE, sw=0.42)] + p
    E.append(Circle((mc[0], t[0][1] - 0.45), 0.38, K['REGALI']['col'], stroke=WHITE, sw=0.16))

    # ---------------- 07 NOTE (Palazzo Spanò)
    t = AREA['NOTE']
    mc, mr = (38.5, 41.8), 4.3
    E += medallion(mc, mr, 'NOTE', f'{MED}/med_NOTE.png')
    p, b = name_pill(mc[0], mc[1] + mr - 0.2, 'NOTE')
    E += arrow((b[0] - 0.2, (b[1] + b[3]) / 2), (t[1][0] + 0.2, (t[1][1] + t[2][1]) / 2), bend=0.3)
    E += p
    pp, pb = place_pill(mc[0], b[3] + 0.35, 'PALAZZO SPANÒ'); E += pp

    # ---------------- 08 PRESEPI (Ufficio Turistico)
    pin = src2cm(2318, 1292)
    mc, mr = (108.5, 41.5), 4.0
    E += medallion(mc, mr, 'PRESEPI', f'{MED}/med_PRESEPI.png')
    p, b = name_pill(mc[0], mc[1] + mr - 0.2, 'PRESEPI', 1.4, 2.0)
    E += p
    pp, pb = place_pill(mc[0], b[3] + 0.35, 'UFFICIO TURISTICO'); E += pp
    E += arrow((pb[2] + 0.2, (pb[1] + pb[3]) / 2), (pin[0], pin[1] - 0.6), bend=-0.35)
    E.append(Circle((pin[0], pin[1] - 0.2), 0.45, K['PRESEPI']['col'], stroke=WHITE, sw=0.16))

    # ---------------- 01 SALINIA (Palazzo VII Aprile)
    t = AREA['SALINIA']
    mc, mr = (134.6, 49.0), 4.8
    E += medallion(mc, mr, 'SALINIA', f'{MED}/med_SALINIA.png')
    p, b = name_pill(mc[0], mc[1] + mr - 0.2, 'SALINIA', 1.55, 2.2)
    E += p
    pp, pb = place_pill(mc[0], b[3] + 0.35, 'PALAZZO VII APRILE'); E += pp
    E += arrow((pb[0] - 0.2, (pb[1] + pb[3]) / 2), (t[1][0] + 0.2, (t[1][1] + t[2][1]) / 2 + 1.5), bend=0.3)

    # ---------------- SAN PIETRO: scheda in basso con i 4 reparti
    sx0, sy0, sx1, sy1 = 52.0, 64.5, 99.0, 93.5
    E.append(RRect(sx0, sy0, sx1, sy1, 2.0, CREAM, stroke=WHITE, sw=0.3))
    E.append(Text((sx0 + sx1) / 2, sy0 + 2.4, 'COMPLESSO MONUMENTALE SAN PIETRO', F_BOLD, 1.7, RED, align='c',
                  spacing=0.1))
    cw = (sx1 - sx0 - 1.6) / 4
    for i, key in enumerate(['DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE']):
        k = K[key]; ccx = sx0 + 0.8 + cw * (i + 0.5)
        E += medallion((ccx, sy0 + 10.6), 4.7, key, f'{MED}/med_{key}.png')
        E.append(Text(ccx, sy0 + 19.6, k['l1'], F_BOLD, 1.3, k['col'], align='c'))
        E.append(Text(ccx, sy0 + 22.4, k['l2'], F_BOLD, 2.3, k['col'], align='c'))
    E.append(Text((sx0 + sx1) / 2, sy1 - 1.6, 'GIOCHI, DOLCI, CINEMA E LABORATORI NEL CHIOSTRO', F_SEMI, 1.15, GREEN,
                  align='c', spacing=0.08))
    tgt = src2cm(1600, 1262)
    E += arrow(((sx0 + sx1) / 2 + 4, sy0 - 0.2), (tgt[0], tgt[1] + 0.2), bend=0.15)

    # ---------------- LEGENDA (2 colonne)
    lx0, ly0, lx1, ly1 = 2.5, 63.0, 49.5, 93.5
    E.append(RRect(lx0, ly0, lx1, ly1, 2.0, CREAM, stroke=WHITE, sw=0.3))
    E.append(Text(lx0 + 2.0, ly0 + 4.1, 'I REGNI DELLA FABBRICA', F_BOLD, 2.6, RED))
    E.append(Text(lx1 - 2.0, ly0 + 4.1, 'SEGUI LA MAGIA E VISITALI TUTTI!', F_SEMI, 1.15, GREEN, align='r', spacing=0.08))
    colw = (lx1 - lx0 - 2) / 2
    for j, key in enumerate(ORDER):
        k = K[key]; col_i, row = j // 4, j % 4
        x = lx0 + 1.0 + col_i * colw; y = ly0 + 6.6 + row * 5.75
        E += badge((x + 2.4, y + 1.9), 1.4, k['n'], k['col'])
        E.append(Text(x + 4.6, y + 1.75, f"{k['l1']} {k['l2']}", F_BOLD, 1.5, k['col']))
        E.append(Text(x + 4.6, y + 3.4, k['luogo'], F_REG, 1.1, INK))

    # ---------------- QR
    qx0, qy0, qx1, qy1 = 117.0, 2.5, 142.5, 21.0
    E.append(RRect(qx0, qy0, qx1, qy1, 2.0, RED, stroke=WHITE, sw=0.3))
    clip = fitz.Rect(330, 4893, 1909, 5862)
    E.append(PdfPage((qx0 + 0.9, qy0 + 0.9, qx1 - 0.9, qy0 + 0.9 + (qx1 - qx0 - 1.8) * clip.height / clip.width),
                     banner, 0, clip=clip))
    E.append(Text((qx0 + qx1) / 2, qy1 - 1.05, 'IL PROGRAMMA COMPLETO, GIORNO PER GIORNO', F_SEMI, 1.05, WHITE,
                  align='c', spacing=0.06))

    # ---------------- BUSSOLA
    E += compass((136.5, 84.5), 5.0, -37.4)

    # ---------------- stelline
    for c, r, col in [((41.5, 5.0), 0.9, GOLD), ((52.0, 6.5), 0.6, WHITE), ((80.0, 5.5), 0.8, GOLD),
                      ((95.0, 12.0), 0.6, GOLD), ((113.5, 6.0), 0.7, GOLD), ((47.0, 36.0), 0.6, GOLD),
                      ((141.0, 25.0), 0.7, GOLD), ((126.0, 40.0), 0.6, GOLD), ((100.5, 47.0), 0.5, GOLD)]:
        E.append(sparkle(c, r, col))
    return E
