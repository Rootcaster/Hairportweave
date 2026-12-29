"""Picture of the strands -> the two pictures of a hairstyle of FFXIV. There, the colour is the one of the character: only light, relief, opacity and place of the highlights come from the picture.

Normal: relief X and Y, highlights, opacity. Mask: shine, roughness, light passing through (always 51 in the game), light and dark of the strands. The usual values were measured on hairstyles of the game."""
import numpy as np
from PIL import Image
from .. import tex, textures
SIZE = 1024, 2048       # smallest and largest side of the result
LIGHT = (5, 50, 95), (105, 150, 200)       # percentiles of the picture, and what they become


def window(UV):
    """((x, y), (width, height)): smallest regular part of the picture that holds every strand."""
    lo, hi = np.percentile(UV, .2, axis=0), np.percentile(UV, 99.8, axis=0); at, size = [], []
    for a, b in zip(lo, hi):
        base = np.floor((a + 1e-3 if abs(a - round(a)) < .02 else a)) if b - a <= 1.02 else 0.
        for n in (8, 4, 2, 1):
            k = np.floor((a - base + .015) * n)
            if b - base <= (k + 1) / n + .015: break
        at.append(base + max(k, 0) / n); size.append(1 / n)
    return tuple(at), tuple(size)
def crop(a, w):
    h, l = a.shape[:2]; (x, y), (dx, dy) = w; x0, y0 = round(x % 1 * l), round(y % 1 * h); return a[y0:y0 + round(dy * h), x0:x0 + round(dx * l)]


def _filled(L, A):
    """Light continued below the empty parts, so that the edges of the strands do not turn dark."""
    levels = [(L * A, A)]
    while min(levels[-1][0].shape) > 1: p, w = levels[-1]; s = lambda x: x[:x.shape[0] // 2 * 2, :x.shape[1] // 2 * 2].reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2).mean((1, 3)); levels.append((s(p), s(w)))
    r = None
    for p, w in reversed(levels):
        q = p / np.maximum(w, 1e-6)
        if r is not None: up = np.repeat(np.repeat(r, 2, 0), 2, 1)[:p.shape[0], :p.shape[1]]; k = np.clip(w * 4, 0, 1); q = q * k + up * (1 - k)
        r = q
    return r
def _soft(a, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], 'edge'), axis=ax, dtype='f8'); n = 2 * r + 1; a = (np.take(c, range(n, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - n), ax)) / n
    return a


# the game cuts the strands at 75 % of opacity, The Sims 4 much lower: the thin ends would disappear
def maps(a):
    """RGBA -> (normal, mask), as .tex files."""
    side = lambda n: int(2 ** np.clip(np.ceil(np.log2(n)), *np.log2(SIZE))); w, h = side(a.shape[1]), side(a.shape[0])
    if (h, w) != a.shape[:2]: a = np.dstack([np.asarray(Image.fromarray(np.ascontiguousarray(a[..., k])).resize((w, h), Image.LANCZOS)) for k in range(4)])       # each channel alone: the colour below the empty parts must not be weighed
    A = a[..., 3] / 255.; L = _filled((a[..., :3] / 255. @ (.3, .55, .15)), A); seen = A > .5; shades = np.percentile(L[seen] if seen.any() else L, LIGHT[0]); shades = np.maximum.accumulate(shades + np.arange(3) * 1e-4)
    light = np.interp(L, shades, LIGHT[1], ) ; over = shades[2] - shades[0]; light = np.where(L > shades[2], np.minimum(200 + (L - shades[2]) / over * 95, 245), np.where(L < shades[0], np.maximum(105 - (shades[0] - L) / over * 95, 60), light))
    relief = light - _soft(light, max(w // 128, 2)); gy, gx = np.gradient(_soft(relief, 1)); scale = 22 / max(np.percentile(np.hypot(gx, gy)[seen] if seen.any() else gx, 95), 1e-3); X, Y = np.clip(128 - gx * scale, 60, 196), np.clip(128 + gy * scale, 60, 196)
    locks = _soft(light, max(w // 256, 1)); high = np.clip((locks - 165) / 35, 0, 1) * 200; byte = lambda *c: np.clip(np.stack([np.broadcast_to(x, L.shape) for x in c], -1) + .5, 0, 255).astype('u1')
    return tex.tex(byte(X, Y, high, A ** .7 * 255)), tex.tex(byte(light, 118 - (light - 150) * .25, 51, light))


def two_sided(b):
    """Material whose strands are drawn on both faces."""
    b = bytearray(b); b[textures.material_flags(b)] &= ~1; return bytes(b)
