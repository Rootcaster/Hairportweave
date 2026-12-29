"""The second colour of the hair (the highlights of the game): where it goes. The blue of the relief picture says how much of it each strand takes. Strands share the same picture, so each amount has its own copy of that picture, with its own material."""
import re
import numpy as np
from . import tex, textures
# key: name
MODES = ('strands', 'Strands'), ('left', 'Left half'), ('right', 'Right half'), ('tips', 'From the middle down'), ('none', 'Nowhere, for the brush')
STEPS = 4       # between nothing and everything
OWN, INVERTED = -1, -2       # the strands of the picture, and the opposite
NAME = re.compile(r'_dye([0-9i])\.mtrl$')
letter = lambda c: 'i' if c == INVERTED else str(c)
number = lambda s: INVERTED if s == 'i' else int(s)


def _smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def base(P, mode, swap):
    """Amount at each point before the brush, or None when the picture decides."""
    if mode == 'strands': return None
    if mode in ('left', 'right'): v = _smooth(.5 + P[:, 0] / .006 * (1 if mode == 'left' else -1))       # the left of the character is on the positive side
    elif mode == 'tips':
        low, high = np.percentile(P[:, 1], (.5, 99.5)) if len(P) else (0, 1); h = max(high - low, 1e-6); v = _smooth(((low + high) / 2 + .15 * h - P[:, 1]) / (.3 * h))
    else: v = np.zeros(len(P))
    return 1 - v if swap else v


def amounts(P, T, pieces, touched, mode='strands', swap=False):
    """What each triangle takes: OWN, INVERTED or a number of STEPS. pieces: strand of each point. touched: [(how much each point is rubbed, True to take the colour off)]"""
    v = base(P, mode, swap); own = v is None; v = np.zeros(len(P)) if own else v; reached = np.zeros(len(P))
    for w, off in touched: v = v * (1 - w) if off else v + (1 - v) * w; reached = np.maximum(reached, w)
    t = v[T].mean(1)
    if mode == 'tips': t = t + (np.modf(np.sin(pieces[T[:, 0]] * 12.9898) * 43758.5453)[0] * .5) * t * (1 - t) * 2       # each strand starts a little higher or lower
    r = np.clip(np.floor(t * STEPS + .5), 0, STEPS).astype(int)
    if own: r[reached[T].mean(1) < .25] = INVERTED if swap else OWN
    return r
def plain(mode, swap, ops): return mode == 'strands' and not swap and not any(o['tool'] == 'dye' for o in ops)


def level(blue, c):
    """The blue of the relief picture for this amount."""
    return blue if c == OWN else 200 - np.minimum(blue, 200) if c == INVERTED else np.full_like(blue, round(255 * c / STEPS))
def renamed(mat, c): return mat if c == OWN else mat.removesuffix('.mtrl') + f'_dye{letter(c)}.mtrl'
def files(raw, c, get):
    """{path: content} of the picture of this amount, and the material that uses it. raw: material of the mod. get: content of a file of the mod or of the game."""
    p = textures.material(raw)[2].get(textures.NORMAL); q = p and p.replace('_norm.tex', f'_dye{letter(c)}.tex')       # the same length: nothing moves in the material
    if not p or q == p or raw.count(p.encode()) != 1: return None, {}
    a = np.asarray(textures.decode(get(p), 4096)).copy(); a[..., 2] = level(a[..., 2], c); return raw.replace(p.encode(), q.encode()), {q: tex.tex(a)}
