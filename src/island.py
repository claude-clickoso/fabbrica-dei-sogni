# Isola del villaggio (contorno organico) + cielo notturno raster + cintura di abeti
import math, numpy as np, cv2
from layout import *

# punti di controllo (cm, formato finito)
CTRL = [(30, 9), (55, 4.8), (85, 5.6), (112, 8.6), (130, 15.5), (139.5, 29), (141.2, 47), (139, 63), (131.5, 75.5),
        (119, 87.5), (104, 93.5), (78, 88.5), (50, 82.5), (25, 79.5), (9, 70), (3.8, 54), (4.8, 37), (9.5, 22),
        (18, 13)]


def catmull(pts, n=24):
    P = np.array(pts, float); out = []
    m = len(P)
    for i in range(m):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out = np.array(out)
    # leggera ondulazione organica
    c = out.mean(0); d = out - c; r = np.hypot(*d.T); ang = np.arctan2(d[:, 1], d[:, 0])
    k = 1 + 0.012 * np.sin(ang * 7 + 0.6) + 0.008 * np.sin(ang * 13 + 2.1)
    return c + d * k[:, None]


OUTLINE = catmull(CTRL)                       # cm (trim)


def cm2src(x, y):
    return (x + BLEED) * S + CX0, (y + BLEED) * S + CY0


OUTLINE_SRC = np.array([cm2src(x, y) for x, y in OUTLINE])


def mask_src(x0, y0, w, h, erode_cm=0.0):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(OUTLINE_SRC - (x0, y0)).astype(np.int32)], 1)
    if erode_cm > 0:
        r = int(erode_cm * S)
        m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    return m


def offset_outline(d_cm, step_cm):
    """punti equidistanti lungo il contorno, spostati verso l'interno di d_cm"""
    P = OUTLINE; Q = np.roll(P, -1, 0); seg = np.hypot(*(Q - P).T); cum = np.r_[0, np.cumsum(seg)]; L = cum[-1]
    out = []
    for s in np.arange(0, L, step_cm):
        i = np.searchsorted(cum, s, 'right') - 1; t = (s - cum[i]) / seg[i]
        p = P[i] + (Q[i] - P[i]) * t; tg = (Q[i] - P[i]) / seg[i]
        nrm = np.array([tg[1], -tg[0]])
        cnt = OUTLINE.astype(np.float32).reshape(-1, 1, 2)
        if cv2.pointPolygonTest(cnt, tuple(map(float, p + nrm * 0.3)), False) < 0:
            nrm = -nrm
        out.append(p + nrm * d_cm)
    return np.array(out)


def sky_raster(ppi=120, seed=5):
    """cielo notturno con stelle (RGB uint8) + maschera alfa (fuori dall'isola, bordo sfumato)"""
    k = ppi / 2.54
    w, h = int(round(PW * k)), int(round(PH * k))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.48
    r = np.sqrt(((xx - cx) / (w * 0.62)) ** 2 + ((yy - cy) / (h * 0.62)) ** 2)
    c0 = np.array([0x3A, 0x4A, 0x9A], np.float32); c1 = np.array([0x14, 0x1A, 0x3F], np.float32)
    t = np.clip(r, 0, 1)[..., None] ** 1.3
    img = c0 * (1 - t) + c1 * t
    del xx, yy, r, t
    # alone luminoso attorno all'isola
    isl = np.zeros((h, w), np.uint8)
    cv2.fillPoly(isl, [np.round((OUTLINE + BLEED) * k * 8).astype(np.int32)], 255, cv2.LINE_AA, shift=3)
    isf = isl.astype(np.float32) / 255
    glow = cv2.GaussianBlur(isf, (0, 0), 1.6 * k) * (1 - isf)
    img = img + glow[..., None] * (np.array([0x9F, 0xB8, 0xF0], np.float32) - img) * 0.75
    # stelle
    rng = np.random.default_rng(seed)
    n = int(PW * PH * 0.09)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if isf[int(min(y, h - 1)), int(min(x, w - 1))] > 0:
            continue
        rr = rng.choice([0.05, 0.07, 0.1, 0.14], p=[0.5, 0.3, 0.15, 0.05]) * k
        col = (255, 255, 255) if rng.random() < 0.75 else (255, 214, 110)
        bg = img[int(min(y, h - 1)), int(min(x, w - 1))]
        halo = tuple(float(v) for v in 0.45 * np.array(col, np.float32) + 0.55 * bg)
        cv2.circle(img, (int(x * 16), int(y * 16)), max(1, int(rr * 2.6 * 16)), halo, -1, cv2.LINE_AA, shift=4)
        cv2.circle(img, (int(x * 16), int(y * 16)), max(1, int(rr * 16)), tuple(float(v) for v in col), -1, cv2.LINE_AA, shift=4)
    alpha = cv2.GaussianBlur(255 - isl, (0, 0), 0.12 * k)
    return np.clip(img, 0, 255).astype(np.uint8), alpha
