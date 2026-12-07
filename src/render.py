# Render: raster foto (200 ppi, a strisce) + PDF vettoriale CMYK FOGRA39
import sys, os, gc, math, numpy as np, cv2, fitz
from PIL import Image, ImageCms
from layout import *
from scene import Path as PPath
import compose

WORK = os.path.dirname(os.path.abspath(__file__))
OUT_PPI = int(os.environ.get('PPI', 200))
HR = OUT_PPI / 2.54                      # px/cm uscita
LR = 20.0                                # px/cm maschere
OW, OH = round(PW * HR), round(PH * HR)
LW, LH = round(PW * LR), round(PH * LR)
FOGRA = "/Library/Application Support/Adobe/Color/Profiles/Recommended/CoatedFOGRA39.icc"
SRGB = "/System/Library/ColorSync/Profiles/sRGB Profile.icc"


def lr(x, y):
    return ((x + BLEED) * LR, (y + BLEED) * LR)


def poly_px(pts, off=(0, 0)):
    return np.array([[(x + BLEED + off[0]) * LR * 8, (y + BLEED + off[1]) * LR * 8] for x, y in pts], np.int32)


def build_masks(E):
    # ombre
    sh = np.zeros((LH, LW), np.float32)
    off = (0.12, 0.24)
    for e in E:
        if not getattr(e, 'shadow', False):
            continue
        for item in e.shadow_pts():
            if isinstance(item, tuple) and item and item[0] == 'stroke':
                _, pts, sw, close = item
                cv2.polylines(sh, [poly_px(pts, off)], close, 1.0, max(1, int(round(sw * LR))), cv2.LINE_AA, shift=3)
            else:
                cv2.fillPoly(sh, [poly_px(item, off)], 1.0, cv2.LINE_AA, shift=3)
    sh = cv2.GaussianBlur(sh, (0, 0), 0.32 * LR)
    # focus (aree dei regni nitide e a colori, resto attenuato)
    fo = np.zeros((LH, LW), np.float32)
    for k, pts in AREA.items():
        cv2.fillPoly(fo, [poly_px(pts)], 1.0, cv2.LINE_AA, shift=3)
    fo = cv2.dilate(fo, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(1.6 * LR), int(1.6 * LR))))
    fo = cv2.GaussianBlur(fo, (0, 0), 0.9 * LR)
    # bagliore colorato attorno alle aree
    gl = np.zeros((LH, LW, 3), np.float32)
    for k, pts in AREA.items():
        cols = AREA_COLS[k]
        m = np.zeros((LH, LW), np.float32)
        cv2.polylines(m, [poly_px(pts)], True, 1.0, int(0.9 * LR), cv2.LINE_AA, shift=3)
        m = cv2.GaussianBlur(m, (0, 0), 1.1 * LR)
        m /= max(m.max(), 1e-6)
        col = np.mean(np.array(cols), 0) if len(cols) > 1 else np.array(cols[0])
        if len(cols) > 1: col = np.array((1.0, 0.86, 0.55))  # San Pietro: bagliore caldo/oro
        gl += m[..., None] * col[None, None, :]
    gl = np.clip(gl, 0, 1)
    return sh, fo, gl


def render_raster(E, out_jpg):
    src = np.load(f'{WORK}/graded.npy')                    # uint16 RGB 3024x4032
    k = HR / S
    sh, fo, gl = build_masks(E)
    out = np.lib.format.open_memmap(f'{WORK}/raster_tmp.npy', mode='w+', dtype=np.uint8, shape=(OH, OW, 3))
    strip, m = 900, 24
    for r0 in range(0, OH, strip):
        r1 = min(OH, r0 + strip)
        a0, a1 = max(0, r0 - m), min(OH, r1 + m)
        M = np.array([[1 / k, 0, 0.5 / k - 0.5], [0, 1 / k, Y0 + (a0 + 0.5) / k - 0.5]], np.float64)
        img = cv2.warpAffine(src, M, (OW, a1 - a0), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_REFLECT)
        img = img.astype(np.float32) / 65535.
        bl = cv2.GaussianBlur(img, (0, 0), 1.7 * k / 2.85)
        img = img + 0.65 * (img - bl)
        bl = cv2.GaussianBlur(img, (0, 0), 0.8)
        img = np.clip(img + 0.25 * (img - bl), 0, 1)
        del bl
        # maschere a bassa risoluzione -> striscia
        ys = (np.arange(a0, a1) + 0.5) / HR * LR - 0.5
        xs = (np.arange(OW) + 0.5) / HR * LR - 0.5
        mx, my = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
        F = cv2.remap(fo, mx, my, cv2.INTER_LINEAR)[..., None]
        SH = cv2.remap(sh, mx, my, cv2.INTER_LINEAR)[..., None]
        GL = cv2.remap(gl, mx, my, cv2.INTER_LINEAR)
        del mx, my
        g = (img * np.array([.2126, .7152, .0722], np.float32)).sum(-1, keepdims=True)
        muted = (g + (img - g) * 0.84) * 0.94
        img = img * (0.0 + F) + muted * (1 - F)
        img = 1 - (1 - img) * (1 - 0.8 * GL)
        img = img * (1 - 0.5 * SH)
        out[r0:r1] = (np.clip(img[r0 - a0:r0 - a0 + (r1 - r0)], 0, 1) * 255 + 0.5).astype(np.uint8)
        del img, F, SH, GL, g, muted
        gc.collect()
        print('strip', r0, flush=True)
    out.flush()
    # sRGB -> CMYK FOGRA39 (percettivo), salvato come JPEG CMYK
    im = Image.fromarray(np.asarray(out))
    if out_jpg.endswith('_cmyk.jpg'):
        tr = ImageCms.buildTransform(SRGB, FOGRA, 'RGB', 'CMYK', renderingIntent=ImageCms.Intent.PERCEPTUAL)
        im = ImageCms.applyTransform(im, tr)
        im.save(out_jpg, quality=95, dpi=(OUT_PPI, OUT_PPI), subsampling=0,
                icc_profile=open(FOGRA, 'rb').read())
    else:
        im.save(out_jpg, quality=95, dpi=(OUT_PPI, OUT_PPI), subsampling=0, icc_profile=open(SRGB, 'rb').read())
    del im, out
    os.remove(f'{WORK}/raster_tmp.npy')


# ---------------- colori vettoriali: sRGB -> CMYK FOGRA39 (colorimetrico relativo)
_tr = None
_cache = {}
def to_cmyk(c):
    global _tr
    if c is None or len(c) != 3:
        return c
    if c in _cache: return _cache[c]
    if _tr is None:
        _tr = ImageCms.buildTransform(SRGB, FOGRA, 'RGB', 'CMYK',
                                      renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
    if c == (1, 1, 1):
        v = (0, 0, 0, 0)
    else:
        px = Image.new('RGB', (1, 1), tuple(int(round(v * 255)) for v in c))
        v = tuple(x / 255 for x in ImageCms.applyTransform(px, _tr).getpixel((0, 0)))
    _cache[c] = v
    return v


def cmykify(E):
    for e in E:
        for attr in ('fill', 'stroke', 'col'):
            if hasattr(e, attr) and isinstance(getattr(e, attr), tuple):
                setattr(e, attr, to_cmyk(getattr(e, attr)))


def render_pdf(E, raster, out_pdf, cmyk=True):
    doc = fitz.open()
    page = doc.new_page(width=PW * PT, height=PH * PT)
    page.insert_image(page.rect, filename=raster)
    if cmyk:
        cmykify(E)
    for e in E:
        e.draw(page, None)
    tb = fitz.Rect(BLEED * PT, BLEED * PT, (BLEED + W) * PT, (BLEED + H) * PT)
    page.set_bleedbox(page.rect)
    page.set_trimbox(tb)
    if cmyk:  # OutputIntent FOGRA39
        icc = open(FOGRA, 'rb').read()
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
    mode = sys.argv[1] if len(sys.argv) > 1 else 'full'
    E = compose.build()
    pass
    tag = sys.argv[2] if len(sys.argv) > 2 else 'out'
    rast = f'{WORK}/{tag}_raster_cmyk.jpg' if mode == 'full' else f'{WORK}/{tag}_raster_rgb.jpg'
    render_raster(E, rast)
    E = compose.build()
    render_pdf(E, rast, f'{WORK}/{tag}.pdf', cmyk=(mode == 'full'))
    print('ok')
