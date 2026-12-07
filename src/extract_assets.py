# Recupera dal PDF esecutivo esistente: sfondo CMYK, medaglioni (CMYK + maschera), pagina banner e logo
import fitz, io, sys, os
from PIL import Image, ImageCms
SRC, A = sys.argv[1], sys.argv[2]
FOGRA = "/Library/Application Support/Adobe/Color/Profiles/Recommended/CoatedFOGRA39.icc"
SRGB = "/System/Library/ColorSync/Profiles/sRGB Profile.icc"
d = fitz.open(SRC); p = d[0]
open(f'{A}/sfondo_cmyk.jpg', 'wb').write(d.xref_stream_raw(5))
keys = ['SALINIA', 'REGALI', 'DOLCEZZE', 'GIOCHI', 'SCHERMO', 'STORIE', 'NOTE', 'PRESEPI']
ims = sorted([im for im in p.get_images(full=True) if im[2] == 1800], key=lambda im: p.get_image_rects(im[0])[0].y0)
tr = ImageCms.buildTransform(FOGRA, SRGB, 'CMYK', 'RGB')
for key, im in zip(keys, ims):
    x, sm = im[0], im[1]
    jpg = d.xref_stream_raw(x)
    open(f'{A}/med/med_{key}_cmyk.jpg', 'wb').write(jpg)
    mask = fitz.Pixmap(d, sm); mask.save(f'{A}/med/med_{key}_alpha.png')
    c = Image.open(io.BytesIO(jpg)); c.load()
    rgb = ImageCms.applyTransform(c.convert('CMYK'), tr)
    a = Image.open(f'{A}/med/med_{key}_alpha.png').convert('L')
    rgb.putalpha(a); rgb.save(f'{A}/med/med_{key}.png')
# pagine sorgente incorporate come Form XObject: 16 = declinazioni p0 (logo), 24 = banner 79x300
for xref, name in [(16, 'declinazioni.pdf'), (24, 'banner_79x300.pdf')]:
    src = fitz.open(SRC)
    bbox = [float(v) for v in src.xref_get_key(xref, 'BBox')[1].strip('[] ').split()]
    pg = src.new_page(width=bbox[2], height=bbox[3])
    src.xref_set_key(pg.xref, 'Resources', src.xref_get_key(xref, 'Resources')[1].replace('\n', ' '))
    cx = src.get_new_xref(); src.update_object(cx, '<<>>'); src.update_stream(cx, src.xref_stream(xref))
    src.xref_set_key(pg.xref, 'Contents', f'{cx} 0 R')
    src.select([src.page_count - 1])
    src.save(f'{A}/{name}', garbage=4, deflate=True)
    if name.startswith('decl'):   # duplica la pagina: il codice usa p0 (colorato)
        pass
    print(name, fitz.open(f'{A}/{name}')[0].rect)
print('ok', len(ims))
