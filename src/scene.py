# Scena: elenco di elementi con disegno vettoriale (PyMuPDF) e ombra raster (OpenCV)
import math, numpy as np, cv2, fitz
from layout import *

# ---------------------------------------------------------------- primitive
class El:
    shadow = True
    def draw(self, page, P): pass           # P(x,y)->fitz.Point (pt pagina)
    def shadow_draw(self, img, f): pass     # f(x,y)->(px,py) int, scala ppcm in self


def _pt(x, y):
    return fitz.Point((x + BLEED) * PT, (y + BLEED) * PT)


def rrect_path(x0, y0, x1, y1, r, n=10):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


class RRect(El):
    def __init__(self, x0, y0, x1, y1, r, fill, stroke=None, sw=0, shadow=True, opacity=1):
        self.b = (x0, y0, x1, y1); self.r = r; self.fill = fill; self.stroke = stroke; self.sw = sw
        self.shadow = shadow; self.opacity = opacity
    def draw(self, page, P):
        x0, y0, x1, y1 = self.b
        sh = page.new_shape()
        sh.draw_polyline([_pt(*p) for p in rrect_path(x0, y0, x1, y1, self.r, 16)])
        sh.finish(color=self.stroke, fill=self.fill, width=self.sw * PT, closePath=True,
                  fill_opacity=self.opacity, lineJoin=1)
        sh.commit()
    def shadow_pts(self):
        return [rrect_path(*self.b, self.r, 8)]


class Circle(El):
    def __init__(self, c, r, fill, stroke=None, sw=0, shadow=True):
        self.c = c; self.r = r; self.fill = fill; self.stroke = stroke; self.sw = sw; self.shadow = shadow
    def draw(self, page, P):
        sh = page.new_shape()
        sh.draw_circle(_pt(*self.c), self.r * PT)
        sh.finish(color=self.stroke, fill=self.fill, width=self.sw * PT)
        sh.commit()
    def shadow_pts(self):
        cx, cy = self.c; r = self.r + self.sw / 2
        return [[(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72)]]


class Text(El):
    shadow = False
    def __init__(self, x, y, text, fontfile, size, color, align='l', spacing=0):
        self.x, self.y, self.t, self.f, self.s, self.col, self.al = x, y, text, fontfile, size, color, align
        self.sp = spacing
    def width(self):
        return tw(self.t, self.f, self.s) + self.sp * max(len(self.t) - 1, 0)
    def draw(self, page, P):
        fname = 'F' + str(abs(hash(self.f)) % 10 ** 6)
        page.insert_font(fontname=fname, fontfile=self.f)
        w = self.width()
        x = self.x - (w / 2 if self.al == 'c' else w if self.al == 'r' else 0)
        if self.sp == 0:
            page.insert_text(_pt(x, self.y), self.t, fontname=fname, fontsize=self.s * PT, color=self.col)
        else:
            for ch in self.t:
                page.insert_text(_pt(x, self.y), ch, fontname=fname, fontsize=self.s * PT, color=self.col)
                x += tw(ch, self.f, self.s) + self.sp
    def shadow_pts(self): return []


class Image(El):
    shadow = False
    def __init__(self, rect, path):
        self.rect = rect; self.path = path
    def draw(self, page, P):
        x0, y0, x1, y1 = self.rect
        r = fitz.Rect(_pt(x0, y0), _pt(x1, y1))
        if getattr(self, 'cmyk', None):
            stream, mask = self.cmyk
            page.insert_image(r, stream=stream, mask=mask, keep_proportion=True)
        else:
            page.insert_image(r, filename=self.path, keep_proportion=True)
    def shadow_pts(self): return []


class PdfPage(El):
    shadow = False
    def __init__(self, rect, doc, pno=0, clip=None, rotate=0):
        self.rect, self.doc, self.pno, self.clip, self.rot = rect, doc, pno, clip, rotate
    def draw(self, page, P):
        x0, y0, x1, y1 = self.rect
        page.show_pdf_page(fitz.Rect(_pt(x0, y0), _pt(x1, y1)), self.doc, self.pno,
                           clip=self.clip, keep_proportion=True, rotate=self.rot)
    def shadow_pts(self): return []


class Path(El):
    """polilinea/curva campionata con tratto; opz. riempimento"""
    def __init__(self, pts, stroke=None, sw=0, fill=None, close=False, shadow=True, dashes=None,
                 fill_opacity=1, cap=1, join=1):
        self.pts = pts; self.stroke = stroke; self.sw = sw; self.fill = fill; self.close = close
        self.shadow = shadow; self.dashes = dashes; self.fo = fill_opacity; self.cap = cap; self.join = join
    def draw(self, page, P):
        sh = page.new_shape()
        sh.draw_polyline([_pt(*p) for p in self.pts])
        sh.finish(color=self.stroke, fill=self.fill, width=self.sw * PT, closePath=self.close,
                  dashes=self.dashes, fill_opacity=self.fo, lineCap=self.cap, lineJoin=self.join)
        sh.commit()
    def shadow_pts(self):
        return [('stroke', self.pts, self.sw, self.close)] if self.fill is None else [self.pts]


def qbez(p0, c, p1, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in np.linspace(0, 1, n)]


def arrow(p0, p1, bend=0.35, col=WHITE, sw=0.36, head=1.05, gap=0.25):
    """freccia curva stile 'mano' (come i riferimenti): curva quadratica + punta aperta"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    p1 = (p1[0] - ux * gap, p1[1] - uy * gap)
    c = ((p0[0] + p1[0]) / 2 - uy * bend * L, (p0[1] + p1[1]) / 2 + ux * bend * L)
    pts = qbez(p0, c, p1)
    tx, ty = p1[0] - pts[-3][0], p1[1] - pts[-3][1]; tl = math.hypot(tx, ty); tx, ty = tx / tl, ty / tl
    a = math.radians(32)
    h1 = (p1[0] - head * (tx * math.cos(a) - ty * math.sin(a)), p1[1] - head * (ty * math.cos(a) + tx * math.sin(a)))
    h2 = (p1[0] - head * (tx * math.cos(-a) - ty * math.sin(-a)), p1[1] - head * (ty * math.cos(-a) + tx * math.sin(-a)))
    return [Path(pts, stroke=col, sw=sw), Path([h1, p1, h2], stroke=col, sw=sw)]


def sparkle(c, r, col=WHITE, k=0.16):
    """stella a 4 punte con lati concavi (come nei materiali del progetto)"""
    cx, cy = c; pts = []
    tips = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    for i in range(4):
        a, b = tips[i], tips[(i + 1) % 4]
        ctrl = (cx + (a[0] - cx + b[0] - cx) * k, cy + (a[1] - cy + b[1] - cy) * k)
        pts += qbez(a, ctrl, b, 14)[:-1]
    return Path(pts, fill=col, close=True, shadow=False)


def star5(c, r, col, rot=0):
    cx, cy = c; pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(-90 + rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Path(pts, fill=col, close=True, shadow=False, stroke=col, sw=r * 0.18, join=1)


# ---------------------------------------------------------------- componenti
def pill_text(cx, top, lines, col, txtcol=WHITE, pad=0.9, align='c'):
    """etichetta arrotondata con 1-2 righe (lista di (testo, font, em))"""
    widths = [tw(t, f, s) for t, f, s in lines]
    w = max(widths) + 2 * pad
    gap = 0.38
    h = pad * 0.75 * 2 + sum(s * CAP for _, _, s in lines) + gap * (len(lines) - 1)
    x0 = cx - w / 2
    els = [RRect(x0, top, x0 + w, top + h, min(1.1, h / 2), col, stroke=WHITE, sw=0.22)]
    y = top + pad * 0.75
    for (t, f, s) in lines:
        y += s * CAP
        els.append(Text(cx, y, t, f, s, txtcol, align='c'))
        y += gap
    return els, (x0, top, x0 + w, top + h)


def badge(c, r, num, col, size=None, ring=0.2):
    size = size or r * 1.08
    return [Circle(c, r, col, stroke=WHITE, sw=ring),
            Text(c[0], c[1] + size * CAP / 2, num, F_BOLD, size, WHITE, align='c')]


def medallion(c, r, key, img):
    k = K[key]; col = k['col']
    els = [Circle(c, r + 0.55, WHITE),
           Circle(c, r + 0.3, col, shadow=False),
           Image((c[0] - r, c[1] - r, c[0] + r, c[1] + r), img)]
    a = math.radians(-135); bc = (c[0] + (r + 0.1) * math.cos(a), c[1] + (r + 0.1) * math.sin(a))
    els += badge(bc, r * 0.33, k['n'], col)
    return els


def area(key, cols, sw=0.34):
    pts = AREA[key] + [AREA[key][0]]
    els = [Path(AREA[key], fill=cols[0], close=True, fill_opacity=0.28 if len(cols) == 1 else 0.0, shadow=False),
           Path(pts, stroke=WHITE, sw=sw + 0.34, close=True, shadow=True)]
    if len(cols) == 1:
        els.append(Path(pts, stroke=cols[0], sw=sw, close=True, shadow=False))
    else:
        d = 0.9; n = len(cols)
        for i, cc in enumerate(cols):
            els.append(Path(pts, stroke=cc, sw=sw, close=True, shadow=False, cap=0,
                            dashes='[%.2f %.2f] %.2f' % (d * PT, d * (n - 1) * PT, i * d * PT)))
    return els


def landmark(text, target_src, pos, end=None, bend=0.3, size=1.75):
    """etichetta luogo di riferimento: pillola crema + testo verde + freccia bianca"""
    t = src2cm(*target_src)
    els, b = pill_text(pos[0], pos[1], [(text, F_BOLD, size)], CREAM, txtcol=GREEN, pad=0.8)
    # contorno pillola in verde scuro sottile invece che bianco
    els[0].stroke = GREEN; els[0].sw = 0.12
    if end is None:
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if t[1] > b[3]: start = (cx, b[3] + 0.15)
        elif t[1] < b[1]: start = (cx, b[1] - 0.15)
        elif t[0] > b[2]: start = (b[2] + 0.15, cy)
        else: start = (b[0] - 0.15, cy)
    else:
        start = end
    return els + arrow(start, t, bend=bend, sw=0.3, head=0.85), b
