# Composizione della mappa: elementi in ordine di disegno
from scene import *

MED = f"{ASSETS}/med"
DECL = f"{ASSETS}/declinazioni.pdf"        # p0 logo base, p1 logo bianco
BANNER = f"{ASSETS}/banner_79x300.pdf"      # contiene box QR + stemma


def build():
    E = []          # elementi sopra la foto
    decl = fitz.open(DECL)
    banner = fitz.open(BANNER)

    # ---------------- aree dei regni
    E += area('SANPIETRO', AREA_COLS['SANPIETRO'])
    E += area('SALINIA', AREA_COLS['SALINIA'])
    E += area('REGALI', AREA_COLS['REGALI'])
    E += area('NOTE', AREA_COLS['NOTE'])

    # badge numerati sulle aree
    sp = AREA['SANPIETRO']
    cy = src2cm(0, 1140)[1]
    for i, key in enumerate(['DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE']):
        x = src2cm(1530 + i * 66, 0)[0]
        E += badge((x, cy), 1.05, K[key]['n'], K[key]['col'], ring=0.16)

    # ---------------- HEADER (rosso, logo bianco)
    hx0, hy0, hx1, hy1 = 2.5, 2.5, 38.5, 31.6
    E.append(RRect(hx0, hy0, hx1, hy1, 2.0, RED, stroke=WHITE, sw=0.3))
    E.append(PdfPage((hx0 + 9.4, hy0 + 0.7, hx1 - 9.4, hy0 + 0.7 + 17.2), decl, 1))
    cx = (hx0 + hx1) / 2
    E.append(Text(cx, 24.0, 'LA MAPPA DEI REGNI', F_BOLD, 4.1, WHITE, align='c'))
    E.append(Text(cx, 27.3, 'LA FABBRICA DEI SOGNI · MARSALA 2026', F_SEMI, 1.42, WHITE, align='c', spacing=0.12))
    E.append(Text(cx, 30.0, '8 DICEMBRE 2026 – 6 GENNAIO 2027', F_SEMI, 1.42, hx('#FFD9A0'), align='c', spacing=0.12))

    # ---------------- 02 L'OFFICINA DEI REGALI (San Giovannello)
    t = AREA['REGALI']
    mc, mr = ((t[0][0] + t[1][0]) / 2, 7.9), 4.9
    E += medallion(mc, mr, 'REGALI', f'{MED}/med_REGALI.png')
    p, b = pill_text(mc[0], mc[1] + mr - 0.2, [(K['REGALI']['l1'], F_BOLD, 1.55), (K['REGALI']['l2'], F_BOLD, 2.2)],
                     K['REGALI']['col'])
    E = E + [Path([(mc[0], b[3] - 0.1), (mc[0], t[0][1] - 0.45)], stroke=WHITE, sw=0.42)] + p
    E.append(Circle((mc[0], t[0][1] - 0.45), 0.38, K['REGALI']['col'], stroke=WHITE, sw=0.16))

    # ---------------- COMPLESSO SAN PIETRO: scheda con 4 reparti
    sx0, sy0, sx1, sy1 = 55.5, 2.5, 113.0, 25.4
    E.append(RRect(sx0, sy0, sx1, sy1, 2.0, CREAM, stroke=WHITE, sw=0.3))
    E.append(Text((sx0 + sx1) / 2, sy0 + 2.25, 'COMPLESSO MONUMENTALE SAN PIETRO', F_BOLD, 1.65, RED, align='c',
                  spacing=0.1))
    cw = (sx1 - sx0 - 1.6) / 4
    for i, key in enumerate(['DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE']):
        k = K[key]; ccx = sx0 + 0.8 + cw * (i + 0.5)
        E += medallion((ccx, sy0 + 9.1), 4.6, key, f'{MED}/med_{key}.png')
        E.append(Text(ccx, sy0 + 17.1, k['l1'], F_BOLD, 1.3, k['col'], align='c'))
        E.append(Text(ccx, sy0 + 19.75, k['l2'], F_BOLD, 2.25, k['col'], align='c'))
    # freccia dalla scheda al complesso
    tgt = src2cm(1560, 990)
    E += arrow((sx0 + 6.0, sy1 + 0.2), tgt, bend=0.28)

    # ---------------- 01 IL REGNO DI SALINIA (Palazzo VII Aprile)
    mc, mr = (100.5, 41.0), 5.0
    E += medallion(mc, mr, 'SALINIA', f'{MED}/med_SALINIA.png')
    p, b = pill_text(mc[0], mc[1] + mr - 0.2, [(K['SALINIA']['l1'], F_BOLD, 1.55), (K['SALINIA']['l2'], F_BOLD, 2.2)],
                     K['SALINIA']['col'])
    E += p
    pp, pb = pill_text(mc[0], b[3] + 0.35, [('PALAZZO VII APRILE', F_BOLD, 1.3)], CREAM, txtcol=GREEN, pad=0.6)
    pp[0].stroke = GREEN; pp[0].sw = 0.1
    E += pp
    t = AREA['SALINIA']
    E += arrow((b[0] - 0.2, (b[1] + b[3]) / 2), (t[1][0] + 0.15, (t[1][1] + t[2][1]) / 2), bend=-0.3)

    # ---------------- 07 LA FABBRICA DELLE NOTE (Palazzo Spanò)
    t = AREA['NOTE']
    mc, mr = (44.3, 31.4), 4.3
    E += medallion(mc, mr, 'NOTE', f'{MED}/med_NOTE.png')
    p, b = pill_text(mc[0], mc[1] + mr - 0.2, [(K['NOTE']['l1'], F_BOLD, 1.4), (K['NOTE']['l2'], F_BOLD, 2.0)],
                     K['NOTE']['col'])
    E += arrow((b[0] - 0.2, (b[1] + b[3]) / 2), (t[1][0] + 0.15, (t[1][1] + t[2][1]) / 2), bend=0.25)
    E += p
    pp, pb = pill_text(mc[0], b[3] + 0.35, [('PALAZZO SPANÒ', F_BOLD, 1.3)], CREAM, txtcol=GREEN, pad=0.6)
    pp[0].stroke = GREEN; pp[0].sw = 0.1
    E += pp

    # ---------------- 08 I PRESEPI DI MARSALA (Ufficio Turistico, fianco nord di Palazzo VII Aprile)
    pin = src2cm(2318, 1292)
    mc, mr = (pin[0] + 0.6, 30.6), 4.0
    E.append(Path([(pin[0], mc[1] + mr + 0.3), (pin[0], pin[1] - 0.35)], stroke=WHITE, sw=0.42))
    E.append(Circle((pin[0], pin[1] - 0.35), 0.42, K['PRESEPI']['col'], stroke=WHITE, sw=0.16))
    E += medallion(mc, mr, 'PRESEPI', f'{MED}/med_PRESEPI.png')
    p, b = pill_text(mc[0] + mr + 6.2, mc[1] - 3.1, [(K['PRESEPI']['l1'], F_BOLD, 1.4), (K['PRESEPI']['l2'], F_BOLD, 2.0)],
                     K['PRESEPI']['col'])
    E += p
    pp, pb = pill_text((b[0] + b[2]) / 2, b[3] + 0.35, [('UFFICIO TURISTICO', F_BOLD, 1.3)], CREAM, txtcol=GREEN, pad=0.6)
    pp[0].stroke = GREEN; pp[0].sw = 0.1
    E += pp

    # ---------------- PUNTI DI RIFERIMENTO
    lm = [
        ('PORTA NUOVA', (262, 1250), (12.0, 41.6), None, 0.35),
        ('CONVENTO DEL CARMINE', (800, 1388), (33.0, 45.4), None, 0.3),
        ('CHIESA MADRE', (2068, 1700), (61.0, 56.5), None, -0.3),
        ('COMUNE', (2420, 2250), (99.0, 67.5), None, 0.3),
        ('PORTA GARIBALDI', (2097, 2575), (62.0, 80.5), None, -0.3),
        ('PORTA MAZARA', (3709, 1290), (127.5, 32.5), None, 0.3),
        ('PIAZZA DEL POPOLO', (3290, 2705), (106.5, 82.0), None, 0.3),
    ]
    for text, tgt, pos, end, bend in lm:
        els, b = landmark(text, tgt, pos, end, bend)
        E += els

    # ---------------- LEGENDA
    lx0, ly0, lx1, ly1 = 2.5, 50.0, 41.5, 93.5
    E.append(RRect(lx0, ly0, lx1, ly1, 2.0, CREAM, stroke=WHITE, sw=0.3))
    E.append(Text(lx0 + 2.0, ly0 + 4.3, 'I REGNI DELLA FABBRICA', F_BOLD, 2.75, RED))
    E.append(Text(lx0 + 2.0, ly0 + 6.55, 'SEGUI LA MAGIA E VISITALI TUTTI!', F_SEMI, 1.2, GREEN, spacing=0.1))
    y = ly0 + 8.6
    for key in ORDER:
        k = K[key]
        E += badge((lx0 + 3.5, y + 1.8), 1.45, k['n'], k['col'])
        E.append(Text(lx0 + 5.9, y + 1.95, f"{k['l1']} {k['l2']}", F_BOLD, 1.75, k['col']))
        E.append(Text(lx0 + 5.9, y + 3.5, k['luogo'], F_REG, 1.22, INK))
        y += 4.25

    # ---------------- QR (dal banner 79x300) su scheda rossa
    qx0, qy0, qx1, qy1 = 117.0, 2.5, 142.5, 21.0
    E.append(RRect(qx0, qy0, qx1, qy1, 2.0, RED, stroke=WHITE, sw=0.3))
    clip = fitz.Rect(330, 4893, 1909, 5862)
    E.append(PdfPage((qx0 + 0.9, qy0 + 0.9, qx1 - 0.9, qy0 + 0.9 + (qx1 - qx0 - 1.8) * clip.height / clip.width),
                     banner, 0, clip=clip))
    E.append(Text((qx0 + qx1) / 2, qy1 - 1.05, 'IL PROGRAMMA COMPLETO, GIORNO PER GIORNO', F_SEMI, 1.05, WHITE,
                  align='c', spacing=0.06))

    # ---------------- BUSSOLA (yaw drone +37,4°: il nord è ruotato di -37,4°)
    E += compass((136.0, 82.5), 5.2, -37.4)

    # ---------------- decorazioni
    for c, r, col in [((40.5, 4.6), 0.9, WHITE), ((52.6, 4.0), 0.55, WHITE), ((54.0, 21.5), 0.7, GOLD),
                      ((115.0, 27.5), 0.8, WHITE), ((107.5, 34.0), 0.55, GOLD), ((106.0, 23.5), 0.7, WHITE),
                      ((43.5, 50.5), 0.75, GOLD), ((45.0, 56.0), 0.5, WHITE), ((141.5, 24.5), 0.6, GOLD),
                      ((128.0, 74.5), 0.6, WHITE)]:
        E.append(sparkle(c, r, col))
    return E


def compass(c, r, north_deg):
    cx, cy = c
    els = [Circle(c, r, CREAM, stroke=WHITE, sw=0.3),
           Circle(c, r - 0.9, None, stroke=hx('#D9CFC0'), sw=0.08, shadow=False)]
    a = math.radians(north_deg)
    def rot(dx, dy):
        return (cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a))
    L = r - 1.15; w = 0.95
    els.append(Path([rot(0, -L), rot(w, 0), rot(0, 0.05), rot(-w, 0)], fill=RED, close=True, shadow=False))
    els.append(Path([rot(0, L), rot(w, 0), rot(0, -0.05), rot(-w, 0)], fill=GREEN, close=True, shadow=False))
    els.append(Circle(c, 0.32, WHITE, shadow=False))
    nx, ny = rot(0, -(r + 1.45))
    els += [Circle((nx, ny), 1.05, RED, stroke=WHITE, sw=0.18),
            Text(nx, ny + 1.35 * CAP / 2, 'N', F_BOLD, 1.35, WHITE, align='c')]
    return els
