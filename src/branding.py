# Elementi d'identità condivisi: logo colorato su disco bianco + stemma Città di Marsala con didascalia grande
from scene import *
from compose import DECL, BANNER

# Times New Roman corsivo: macOS, poi Windows; FDS_FONT_CITTA per indicarne un altro
F_CITTA = risorsa('FDS_FONT_CITTA',
                  '/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf',
                  os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'Fonts', 'timesi.ttf'))
BLU_STEMMA = hx('#2D499A')
STEMMA_NOCAP = fitz.Rect(1270.6, 5014.84, 1505.56, 5372.6)    # stemma vettoriale senza la piccola didascalia
LOGO_R = 247.5 / 566.93                                       # raggio anello / lato pagina (declinazioni p0)
HALO = 1.075                                                  # disco bianco oltre l'anello rosso


def logo_colorato(cx, cy, d):
    """logo colorato (declinazioni p0) su disco bianco di diametro d"""
    S = d / (2 * LOGO_R * HALO)
    return [Circle((cx, cy), d / 2, WHITE, shadow=False),
            PdfPage((cx - S / 2, cy - S / 2, cx + S / 2, cy + S / 2), fitz.open(DECL), 0)]


def stemma(x0, y0, w, cap_w=None, gap=0.5):
    """stemma largo w (in alto a sinistra in x0,y0) + 'Città di Marsala' grande; ritorna (elementi, altezza)"""
    h = w * STEMMA_NOCAP.height / STEMMA_NOCAP.width
    E = [PdfPage((x0, y0, x0 + w, y0 + h), fitz.open(BANNER), 0, clip=STEMMA_NOCAP)]
    cw = cap_w or w * 1.15
    s = cw / tw('Città di Marsala', F_CITTA, 1.0)
    E.append(Text(x0 + w / 2, y0 + h + gap + s * 0.72, 'Città di Marsala', F_CITTA, s, BLU_STEMMA, align='c'))
    return E, h + gap + s * 0.72 + s * 0.22
