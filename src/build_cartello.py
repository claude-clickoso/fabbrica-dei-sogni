# Esecutivo cartello 145x96 CMYK FOGRA39: sfondo e medaglioni originali (assets/), grafica vettoriale da cartello.py
# uso: FDS_ASSETS=../assets python3 build_cartello.py <out.pdf>
import sys, os, re, fitz
from layout import *
import render
from scene import Image as SImg
from render2 import draw_shadow
import cartello, fix_smask

OUT = sys.argv[1]
E = cartello.build()
for e in E:
    if isinstance(e, SImg):
        base = e.path[:-4]
        e.cmyk = (open(base + '_cmyk.jpg', 'rb').read(), open(base + '_alpha.png', 'rb').read())
render.cmykify(E)
doc = fitz.open(); page = doc.new_page(width=PW * PT, height=PH * PT)
page.insert_image(page.rect, stream=open(f'{ASSETS}/sfondo_cmyk.jpg', 'rb').read())
for e in E:
    if getattr(e, 'shadow', False):
        draw_shadow(page, e, render.to_cmyk)
    e.draw(page, None)
page.set_bleedbox(page.rect)
page.set_trimbox(fitz.Rect(BLEED * PT, BLEED * PT, (BLEED + W) * PT, (BLEED + H) * PT))
icc = open(render.FOGRA, 'rb').read()
x = doc.get_new_xref(); doc.update_object(x, '<< /N 4 >>'); doc.update_stream(x, icc)
oi = doc.get_new_xref()
doc.update_object(oi, '<< /Type /OutputIntent /S /GTS_PDFX /OutputConditionIdentifier (FOGRA39) '
                      '/RegistryName (http://www.color.org) /Info (Coated FOGRA39 \\(ISO 12647-2:2004\\)) '
                      '/DestOutputProfile %d 0 R >>' % x)
doc.xref_set_key(doc.pdf_catalog(), 'OutputIntents', '[%d 0 R]' % oi)
print('smask corrette:', fix_smask.fix(doc))
doc.set_metadata({'title': 'La Fabbrica dei Sogni – Cartello affissione 145x96 cm', 'author': 'Clickoso',
                  'creator': 'La Fabbrica dei Sogni · Marsala 2026'})
doc.save(OUT, garbage=3, deflate=True); doc.close()
print('ok', OUT)
