# Layout condiviso (cm, coordinate del formato rifilato 145x96, origine in alto a sinistra)
import os, math
import fitz

W, H = 145.0, 96.0          # formato finito
BLEED = 0.5                 # abbondanza per lato (cm)
PW, PH = W + 2 * BLEED, H + 2 * BLEED
PT = 72 / 2.54              # pt per cm

ASSETS = os.environ.get("FDS_ASSETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
F_BOLD = f"{ASSETS}/font/Antonio-Bold.ttf"
F_SEMI = f"{ASSETS}/font/Antonio-SemiBold.ttf"
F_REG = f"{ASSETS}/font/Antonio-Regular.ttf"
F_MED = f"{ASSETS}/font/Antonio-Medium.ttf"


def risorsa(env, *candidati):
    """Risorsa di sistema (profilo colore, font): la variabile d'ambiente `env` se impostata,
    altrimenti il primo percorso esistente; se non ne esiste nessuno, il primo candidato."""
    if os.environ.get(env):
        return os.environ[env]
    return next((p for p in candidati if os.path.exists(p)), candidati[0])


_ADOBE_WIN = os.path.join(os.environ.get("CommonProgramFiles", r"C:\Program Files\Common Files"),
                          "Adobe", "Color", "Profiles", "Recommended")
_COLOR_WIN = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "spool", "drivers", "color")
# profili colore: macOS, poi Windows; FDS_FOGRA e FDS_SRGB per indicarne altri
FOGRA = risorsa("FDS_FOGRA",
                "/Library/Application Support/Adobe/Color/Profiles/Recommended/CoatedFOGRA39.icc",
                os.path.join(_ADOBE_WIN, "CoatedFOGRA39.icc"),
                os.path.join(_COLOR_WIN, "CoatedFOGRA39.icc"))
SRGB = risorsa("FDS_SRGB",
               "/System/Library/ColorSync/Profiles/sRGB Profile.icc",
               os.path.join(_COLOR_WIN, "sRGB Color Space Profile.icm"))

# --- mappa: mappatura pagina(cm, con abbondanza) <-> pixel sorgente 4032x3024, ritaglio sulle attrazioni
SRC_W, SRC_H = 4032, 3024
CX0, CY0, CX1, CY1 = 150, 225, 2750, 1952
S = (CX1 - CX0) / PW                 # px sorgente per cm (17,8)
Y0 = CY0


def src2cm(x, y):
    """pixel sorgente -> cm nel formato finito (trim)"""
    return (x - CX0) / S - BLEED, (y - CY0) / S - BLEED


def cm_poly(pts):
    return [src2cm(x, y) for x, y in pts]


# --- colori (RGB 0-1)
def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

RED = hx('#C5383A')
GREEN = hx('#2E6440')
CREAM = hx('#FBF6EE')
WHITE = (1, 1, 1)
INK = hx('#3A2A22')
GOLD = hx('#F5C542')

K = {  # numero, righe nome, colore, luogo
    'SALINIA':  dict(n='01', l1='IL REGNO', l2='DI SALINIA', col=hx('#37C49A'), luogo='Palazzo VII Aprile'),
    'REGALI':   dict(n='02', l1='L’OFFICINA', l2='DEI REGALI', col=hx('#559162'), luogo='Ex Chiesa di San Giovannello'),
    'DOLCEZZE': dict(n='03', l1='IL REPARTO DELLE', l2='DOLCEZZE', col=hx('#E4108F'), luogo='Complesso monumentale San Pietro'),
    'GIOCHI':   dict(n='04', l1='IL REPARTO DEI', l2='GIOCHI', col=hx('#8F0F4A'), luogo='Complesso monumentale San Pietro'),
    'SCHERMO':  dict(n='05', l1='LO SCHERMO', l2='INCANTATO', col=hx('#F0612F'), luogo='San Pietro · sala conferenze'),
    'STORIE':   dict(n='06', l1='LA STAMPERIA', l2='DELLE STORIE', col=hx('#6B4428'), luogo='San Pietro · contrade'),
    'NOTE':     dict(n='07', l1='LA FABBRICA', l2='DELLE NOTE', col=hx('#3A1690'), luogo='Palazzo Spanò · Via XI Maggio'),
    'PRESEPI':  dict(n='08', l1='I PRESEPI', l2='DI MARSALA', col=hx('#3A78E0'), luogo='S. Antonino · Ufficio Turistico'),
}
ORDER = ['SALINIA', 'REGALI', 'DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE', 'NOTE', 'PRESEPI']

# --- aree dei regni (pixel sorgente, poi in cm)
AREA_SRC = {
    'SALINIA': [(2240, 1292), (2358, 1292), (2358, 1462), (2240, 1462)],
    'NOTE': [(518, 1140), (588, 1140), (597, 1238), (518, 1238)],
    'REGALI': [(1305, 716), (1398, 716), (1398, 840), (1305, 840)],
    'SANPIETRO': [(1405, 1000), (1655, 1000), (1655, 985), (1760, 985), (1760, 972), (1812, 972),
                  (1812, 1262), (1405, 1262)],
}
AREA = {k: cm_poly(v) for k, v in AREA_SRC.items()}
AREA_COLS = {'SALINIA': [K['SALINIA']['col']], 'REGALI': [K['REGALI']['col']], 'NOTE': [K['NOTE']['col']],
             'SANPIETRO': [K[k]['col'] for k in ('DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE')]}

# --- punti di riferimento (target in pixel sorgente)
LANDMARKS = [
    # testo, target(src px), posizione etichetta (cm, centro), lato da cui parte la freccia
    ('PORTA NUOVA', (262, 1250)),
    ('CONVENTO DEL CARMINE', (800, 1388)),
    ('CHIESA MADRE', (2068, 1640)),
    ('PALAZZO COMUNALE', (2420, 2250)),
    ('PORTA GARIBALDI', (2097, 2575)),
    ('PORTA MAZARA', (3709, 1290)),
    ('PIAZZA DEL POPOLO', (3290, 2705)),
]

# --- font helper
_fonts = {}
def font(path):
    if path not in _fonts:
        _fonts[path] = fitz.Font(fontfile=path)
    return _fonts[path]

def tw(text, path, size_cm):
    """larghezza testo in cm per corpo (size_cm = em in cm)"""
    return font(path).text_length(text, fontsize=size_cm)

CAP = 0.86  # altezza maiuscole Antonio / em (misurata)
