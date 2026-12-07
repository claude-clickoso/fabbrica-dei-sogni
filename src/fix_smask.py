# Rende le SMask conformi (ColorSpace /DeviceGray) per Acrobat, Quartz e RIP
import fitz, re


def fix(doc):
    n = 0
    for x in range(1, doc.xref_length()):
        try:
            o = doc.xref_object(x, compressed=True)
        except Exception:
            continue
        if '/Subtype/Image' not in o:
            continue
        m = re.search(r'/SMask (\d+) 0 R', o)
        if m:
            sx = int(m.group(1))
            doc.xref_set_key(sx, 'ColorSpace', '/DeviceGray')
            doc.xref_set_key(sx, 'DecodeParms', 'null')
            n += 1
    return n


if __name__ == '__main__':
    import sys
    d = fitz.open(sys.argv[1]); print('smask', fix(d)); d.save(sys.argv[2], garbage=3, deflate=True)
