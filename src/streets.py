# Rete stradale principale (pixel sorgente 4032x3024), tracciata a mano sulla foto
# ogni voce: (punti, larghezza px)
STREETS = [
    # Via XI Maggio (Cassaro)
    ([(120, 1258), (700, 1262), (1400, 1268), (1820, 1272), (2250, 1281), (2780, 1287)], 30),
    # strada nord orizzontale
    ([(120, 494), (700, 498), (1040, 514), (1450, 517), (1830, 512), (2250, 512), (2780, 515)], 26),
    # strada sud orizzontale
    ([(120, 1892), (900, 1897), (1400, 1902), (1820, 1910), (2210, 1915), (2780, 1920)], 26),
    # verticale lunga (x~1830)
    ([(1834, 200), (1834, 512), (1830, 1272), (1812, 1600), (1808, 1980)], 26),
    # verticale x~2045 (tra 512 e Cassaro), poi x~2103 a nord
    ([(2045, 512), (2045, 1281)], 24),
    ([(2103, 200), (2103, 512)], 18),
    # verticale x~2250 a nord del Cassaro, poi a fianco del Duomo
    ([(2271, 200), (2262, 512), (2250, 1100), (2250, 1281)], 26),
    ([(2212, 1281), (2212, 1600), (2212, 1980)], 26),
    # verticale x~2688 (est)
    ([(2688, 200), (2688, 512), (2685, 1287)], 24),
    # verticali nord-ovest
    ([(1666, 200), (1666, 514)], 18),
    ([(1452, 200), (1452, 517)], 20),
    # lato est del chiostro grande (parcheggio)
    ([(1047, 514), (1047, 960), (1040, 1262)], 22),
    # lato ovest di San Pietro
    ([(1400, 517), (1398, 1268)], 18),
    # verticale x~1400 (sud del Cassaro)
    ([(1400, 1268), (1400, 1902), (1400, 1980)], 24),
    # verticale x~260 (ovest)
    ([(260, 494), (258, 1258)], 20),
    # strada sud-est orizzontale (y~1488) e diagonale
    ([(2212, 1486), (2600, 1490), (2780, 1494)], 24),
    ([(2610, 1490), (2560, 1620), (2470, 1820), (2430, 1920)], 24),
]
# piazze / spazi aperti (poligoni)
PLAZAS = [
    [(1924, 1294), (2212, 1294), (2212, 1418), (1924, 1418)],     # piazza della Repubblica
]
