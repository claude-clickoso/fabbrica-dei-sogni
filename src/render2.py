# PDF interamente vettoriale (CMYK FOGRA39) + anteprima JPG
import sys, io, fitz
from PIL import Image as PI, ImageCms
from layout import *
import render, vec, compose2
from scene import Image as SImg, El

SH_OFF = (0.14, 0.26); SH_COL = (0.33, 0.38, 0.55)


def draw_shadow(page, e, conv):
    sh = page.new_shape(); any_ = False
    for item in e.shadow_pts():
        if isinstance(item, tuple) and item and item[0] == 'stroke':
            _, pts, sw, close = item
            sh.draw_polyline([fitz.Point((x + BLEED + SH_OFF[0]) * PT, (y + BLEED + SH_OFF[1]) * PT) for x, y in pts])
            sh.finish(color=conv(SH_COL), width=sw * PT, closePath=close, stroke_opacity=0.28, lineCap=1, lineJoin=1)
        else:
            sh.draw_polyline([fitz.Point((x + BLEED + SH_OFF[0]) * PT, (y + BLEED + SH_OFF[1]) * PT) for x, y in item])
            sh.finish(fill=conv(SH_COL), color=None, closePath=True, fill_opacity=0.28)
        any_ = True
    if any_:
        sh.commit()


def build_pdf(out_pdf, cmyk=True):
    E = compose2.build(cmyk)
    conv = render.to_cmyk if cmyk else (lambda c: c)
    vec.CONV['f'] = render.to_cmyk if cmyk else None
    if cmyk:
        tr = ImageCms.buildTransform(render.SRGB, render.FOGRA, 'RGB', 'CMYK',
                                     renderingIntent=ImageCms.Intent.PERCEPTUAL)
        cache = {}
        for e in E:
            if isinstance(e, SImg):
                if e.path not in cache:
                    im = PI.open(e.path).convert('RGBA')
                    c = ImageCms.applyTransform(im.convert('RGB'), tr)
                    b = io.BytesIO(); c.save(b, 'JPEG', quality=96, subsampling=0)
                    m = io.BytesIO(); im.getchannel('A').save(m, 'PNG')
                    cache[e.path] = (b.getvalue(), m.getvalue())
                e.cmyk = cache[e.path]
        render.cmykify([e for e in E if isinstance(e, El)])
    doc = fitz.open()
    page = doc.new_page(width=PW * PT, height=PH * PT)
    for e in E:
        if getattr(e, 'shadow', False) and isinstance(e, El):
            draw_shadow(page, e, conv)
        e.draw(page, None)
    tb = fitz.Rect(BLEED * PT, BLEED * PT, (BLEED + W) * PT, (BLEED + H) * PT)
    page.set_bleedbox(page.rect); page.set_trimbox(tb)
    if cmyk:
        icc = open(render.FOGRA, 'rb').read()
        x = doc.get_new_xref(); doc.update_object(x, '<< /N 4 >>'); doc.update_stream(x, icc)
        oi = doc.get_new_xref()
        doc.update_object(oi, '<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (FOGRA39) '
                              '/RegistryName (http://www.color.org) /Info (Coated FOGRA39 \\(ISO 12647-2:2004\\)) '
                              '/DestOutputProfile %d 0 R >>' % x)
        doc.xref_set_key(doc.pdf_catalog(), 'OutputIntents', '[%d 0 R]' % oi)
    doc.set_metadata({'title': 'La Fabbrica dei Sogni – Mappa dei Regni 145x96 cm', 'author': 'Clickoso',
                      'creator': 'La Fabbrica dei Sogni · Marsala 2026'})
    doc.save(out_pdf, garbage=3, deflate=True)
    doc.close()


if __name__ == '__main__':
    out = sys.argv[1]; cm = (sys.argv[2] if len(sys.argv) > 2 else 'cmyk') == 'cmyk'
    build_pdf(out, cm)
    d = fitz.open(out)
    pix = d[0].get_pixmap(dpi=int(sys.argv[3]) if len(sys.argv) > 3 else 20, clip=d[0].trimbox)
    pix.save(out.replace('.pdf', '_prev.png'))
    print('ok', pix.width, pix.height)
