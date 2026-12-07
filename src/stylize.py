# Stile "mappa da parco a tema" a partire dal ritaglio della foto drone
import sys, numpy as np, cv2

WORK = '/private/tmp/claude-501/s/911403561671/scratchpad/work'
CX0, CY0, CX1, CY1 = 150, 225, 2750, 1952      # ritaglio in px sorgente


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def load_crop():
    g = np.load(f'{WORK}/graded.npy')[CY0:CY1, CX0:CX1]
    return (g.astype(np.float32) / 65535.)


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def masks(img):
    """maschere a risoluzione sorgente: strade/spazi aperti, verde"""
    u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    lab = cv2.cvtColor(u8, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255; a = lab[..., 1] - 128; b = lab[..., 2] - 128
    C = np.hypot(a, b)
    # verde (alberi, giardini)
    green = ((a < -6) & (L < 70) & (b > -5)).astype(np.uint8)
    green = cv2.morphologyEx(green, cv2.MORPH_OPEN, disk(2))
    green = cv2.morphologyEx(green, cv2.MORPH_CLOSE, disk(6))
    n, lab_, st, _ = cv2.connectedComponentsWithStats(green)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] > 250
    green = keep[lab_].astype(np.uint8)
    # strade: scure, poco sature, connesse e abbastanza larghe
    dark = ((L < 33) & (C < 22)).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, disk(2))
    core = cv2.morphologyEx(dark, cv2.MORPH_OPEN, disk(6))          # tolgo ombre sottili dei parapetti
    street = cv2.dilate(core, disk(6)) & dark
    street = cv2.morphologyEx(street, cv2.MORPH_CLOSE, disk(4))
    n, lab_, st, _ = cv2.connectedComponentsWithStats(street)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] > 1500
    street = keep[lab_].astype(np.uint8)
    street[green > 0] = 0
    return street, green, L


if __name__ == '__main__':
    img = load_crop()
    street, green, L = masks(img)
    np.save(f'{WORK}/m_street.npy', street); np.save(f'{WORK}/m_green.npy', green)
    vis = (np.clip(img, 0, 1) * 255).astype(np.uint8).copy()
    vis[street > 0] = (vis[street > 0] * 0.3 + np.array([255, 220, 120]) * 0.7).astype(np.uint8)
    vis[green > 0] = (vis[green > 0] * 0.3 + np.array([40, 255, 60]) * 0.7).astype(np.uint8)
    cv2.imwrite(f'{WORK}/st_masks.jpg', cv2.cvtColor(cv2.resize(vis, (1300, 864), interpolation=cv2.INTER_AREA),
                                                    cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('street %.1f%%  green %.1f%%' % (street.mean() * 100, green.mean() * 100))
