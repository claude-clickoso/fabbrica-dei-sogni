import fitz, sys, re
d = fitz.open(sys.argv[1]); p = d[0]
cm = lambda r: tuple(round(v / 72 * 2.54, 2) for v in r)
print('Media', cm(p.rect), 'Trim', cm(p.trimbox), 'Bleed', cm(p.bleedbox))
print('OutputIntents' in d.xref_object(d.pdf_catalog()))
bad = 0
for x in range(1, d.xref_length()):
    o = d.xref_object(x, compressed=True)
    m = re.search(r'/SMask (\d+) 0 R', o)
    if '/Subtype/Image' in o and m and '/DeviceGray' not in d.xref_object(int(m.group(1)), compressed=True):
        bad += 1
print('smask non DeviceGray:', bad)
cs = set(re.findall(r'/ColorSpace/(\w+)', ' '.join(d.xref_object(x, compressed=True) for x in range(1, d.xref_length()))))
print('colorspaces', cs, 'rgb ops:', sum(len(re.findall(rb'\brg\b|\bRG\b', d.xref_stream(x) or b'')) for x in range(1, d.xref_length()) if d.xref_is_stream(x) and not d.xref_is_image(x) if 'Font' not in d.xref_object(x)))
