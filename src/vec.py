# Disegno vettoriale (PyMuPDF) della base "villaggio" + ghirlande di luci
import math, numpy as np, fitz
from layout import *
import village, streets

CONV = {'f': None}           # funzione colore (sRGB -> CMYK) impostata dal render


def C(c):
    return CONV['f'](c) if CONV['f'] else c


def P(x, y):
    """px sorgente -> punto pagina (pt)"""
    return fitz.Point((x - CX0) / S * PT, (y - CY0) / S * PT)


class VillageBase:
    shadow = False

    def __init__(self, scene, ground=True):
        self.S = scene; self.ground = ground

    def shadow_pts(self):
        return []

    def draw(self, page, _):
        if not self.ground:
            return self.draw_items(page)
        sh = page.new_shape()
        # terreno innevato
        sh.draw_rect(page.rect); sh.finish(fill=C(village.SNOW), color=None)
        # strade: bordo + lastricato
        k = PT / S
        for pts, sw in streets.STREETS:
            sh.draw_polyline([P(*p) for p in pts]); sh.finish(color=C(village.PAVE_EDGE), width=(sw + 3) * k,
                                                               lineCap=1, lineJoin=1, closePath=False)
        for pl in streets.PLAZAS:
            sh.draw_polyline([P(*p) for p in pl]); sh.finish(fill=C(village.PAVE_EDGE), color=C(village.PAVE_EDGE),
                                                            width=3 * k, closePath=True, lineJoin=1)
        for pts, sw in streets.STREETS:
            sh.draw_polyline([P(*p) for p in pts]); sh.finish(color=C(village.PAVE), width=(sw - 1) * k,
                                                               lineCap=1, lineJoin=1, closePath=False)
        for pl in streets.PLAZAS:
            sh.draw_polyline([P(*p) for p in pl]); sh.finish(fill=C(village.PAVE), color=None, closePath=True)
        # zone colorate dei regni (terreno) e via d'oro (Via XI Maggio)
        for i, (c, r, col) in enumerate(village.ZONES):
            sh.draw_polyline([P(*q) for q in village.zone_poly(c, r, i)])
            sh.finish(fill=C(col), color=None, closePath=True, fill_opacity=0.75)
        pts, sw = streets.STREETS[0]
        sh.draw_polyline([P(*p) for p in pts]); sh.finish(color=C(village.hexc('#FBE1A0')), width=(sw - 6) * k,
                                                           lineCap=1, lineJoin=1, closePath=False, stroke_opacity=0.9)
        sh.commit()
        self.draw_items(page)

    def draw_items(self, page):
        # ombre portate (un solo tracciato, trasparenza unica)
        sh = page.new_shape()
        for poly in self.S.shadows:
            sh.draw_polyline([P(*p) for p in poly])
        sh.finish(fill=C(village.SHADOW), color=None, closePath=True, fill_opacity=0.3, even_odd=False)
        sh.commit()
        # oggetti in ordine di profondita'
        sh = page.new_shape()
        for z, prims in sorted(self.S.items, key=lambda t: t[0]):
            for p in prims:
                if p[0] == 'poly':
                    sh.draw_polyline([P(*q) for q in p[1]])
                    sh.finish(fill=C(p[2]), color=None, closePath=True)
                else:
                    sh.draw_circle(P(*p[1]), p[2] / S * PT)
                    sh.finish(fill=C(p[3]), color=None)
        sh.commit()


class Garland:
    """filo di lucine natalizie lungo una polilinea (px sorgente), a festoni"""
    shadow = False

    def __init__(self, pts, span=110, sag=9, off=(0, 0), r=2.3):
        self.pts = [(x + off[0], y + off[1]) for x, y in pts]; self.span = span; self.sag = sag; self.r = r

    def shadow_pts(self):
        return []

    def samples(self):
        pts = np.array(self.pts, float)
        seg = np.hypot(*np.diff(pts, axis=0).T); L = seg.sum(); cum = np.r_[0, np.cumsum(seg)]
        def at(s):
            i = min(np.searchsorted(cum, s, 'right') - 1, len(seg) - 1); t = (s - cum[i]) / seg[i]
            return pts[i] + (pts[i + 1] - pts[i]) * t, (pts[i + 1] - pts[i]) / seg[i]
        n = max(1, int(L / self.span)); out = []
        for j in range(n):
            s0, s1 = j * L / n, (j + 1) * L / n
            arc = []
            for t in np.linspace(0, 1, 24):
                p, d = at(s0 + (s1 - s0) * t)
                nrm = np.array([-d[1], d[0]]) if d[0] >= 0 else np.array([d[1], -d[0]])
                arc.append(p + nrm * self.sag * math.sin(math.pi * t))
            out.append(arc)
        return out

    def draw(self, page, _):
        cols = [(0.96, 0.77, 0.26), (0.89, 0.06, 0.56), (0.23, 0.47, 0.88), (0.94, 0.38, 0.18), (0.22, 0.77, 0.6)]
        sh = page.new_shape()
        arcs = self.samples()
        for arc in arcs:
            sh.draw_polyline([P(*p) for p in arc])
        sh.finish(color=C(village.hexc('#3A2A22')), width=0.6 * PT / S * 1.0, closePath=False, lineCap=1)
        k = 0
        for arc in arcs:
            for p in arc[2:-2:3]:
                sh.draw_circle(P(*p), self.r * 1.9 / S * PT); sh.finish(fill=C((1, 0.97, 0.85)), color=None,
                                                                        fill_opacity=0.45)
                sh.draw_circle(P(*p), self.r / S * PT); sh.finish(fill=C(cols[k % 5]), color=None); k += 1
            sh.draw_circle(P(*arc[0]), 2.6 / S * PT); sh.finish(fill=C(village.hexc('#3A2A22')), color=None)
        sh.commit()


class Sky:
    """cielo notturno raster (fuori dall'isola) con maschera alfa"""
    shadow = False

    def __init__(self, ppi=120, cmyk=True):
        import island, io
        from PIL import Image as PI, ImageCms
        import render
        rgb, a = island.sky_raster(ppi)
        im = PI.fromarray(rgb)
        b = io.BytesIO()
        if cmyk:
            tr = ImageCms.buildTransform(render.SRGB, render.FOGRA, 'RGB', 'CMYK',
                                         renderingIntent=ImageCms.Intent.PERCEPTUAL)
            ImageCms.applyTransform(im, tr).save(b, 'JPEG', quality=94, subsampling=0)
        else:
            im.save(b, 'JPEG', quality=94)
        m = io.BytesIO(); PI.fromarray(a).save(m, 'PNG')
        self.stream, self.mask = b.getvalue(), m.getvalue()

    def shadow_pts(self):
        return []

    def draw(self, page, _):
        page.insert_image(page.rect, stream=self.stream, mask=self.mask)


class Rim:
    """bordo di neve dell'isola"""
    shadow = False

    def shadow_pts(self):
        return []

    def draw(self, page, _):
        import island
        pts = [fitz.Point((x + BLEED) * PT, (y + BLEED) * PT) for x, y in island.OUTLINE]
        sh = page.new_shape()
        sh.draw_polyline(pts); sh.finish(color=C(village.hexc('#DCE6F3')), width=0.9 * PT, closePath=True, lineJoin=1)
        sh.draw_polyline(pts); sh.finish(color=C((1, 1, 1)), width=0.5 * PT, closePath=True, lineJoin=1)
        sh.commit()
