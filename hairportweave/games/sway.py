"""Long strands that swing. The other games do not say how a hairstyle moves in a way that FFXIV can use, so its long strands are held by the bones of a hairstyle of FFXIV, which every race has. Nothing of the game goes into the pack: only the number of this skeleton.

How much each height follows these bones was measured on the hairstyles of the game."""
from functools import lru_cache
import numpy as np
from .. import sqpack, swing
SKELETON = 182
CHAINS = [(f'{n}_{s}', [f'j_ex_h{SKELETON:04}_{n}{i:02}_{s}' for i in range(1, k + 1)]) for n, k, l in (('sidehair_c', 2, 'lr'), ('sidehair_a', 3, 'lr'), ('backhair_a', 2, 'lrc')) for s in l]
HELD, FREE = .015, .135       # from a little above the first bone, the strands leave the head; that far below, they are free
LONG = .06, .03       # a hairstyle swings when this share (second number) of it hangs that far below the first bones


def _soft(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
@lru_cache(None)
def _chains(race):
    """[(angle around the neck, [names], heights of the bones)], in the order of the angles."""
    b = sqpack.read(swing.bones_file(race, SKELETON))
    if not b or not swing.names(b): return []       # absent or unreadable: the hairstyle follows the head
    _, k = swing._tree(b); at = dict(zip([o['name'] for o in k['bones']], [m[:3, 3] for m in swing._whole(k['parentIndices'], k['referencePose'])]))
    if any(o not in at for _, l in CHAINS for o in l): return []
    r = [(_angle(np.mean([at[o] for o in l], axis=0)[None])[0], l, [at[o][1] for o in l]) for _, l in CHAINS]; return sorted(r)
def _angle(P): return np.arctan2(P[:, 0], P[:, 2])
def long(P, race):
    c = _chains(race); return bool(c and (P[:, 1] < np.mean([h[0] for _, _, h in c]) - LONG[0]).mean() > LONG[1])


def hold(P, W, bones, race):
    """(bones, weights) of strands that hang from the head. W: the weights without any swing."""
    c = _chains(race); a = _angle(P); turn = np.array([x for x, _, _ in c]); n = len(c); names = [*bones, *(o for _, l, _ in c for o in l)]; i = np.searchsorted(turn, a) % n; before = (i - 1) % n; t = ((a - turn[before]) % (2 * np.pi)) / ((turn[i] - turn[before]) % (2 * np.pi)); t = _soft(t); share = np.zeros((len(P), n)); rows = np.arange(len(P)); share[rows, before] = 1 - t; share[rows, i] += t
    top = share @ np.array([h[0] for _, _, h in c]); free = _soft((top + HELD - P[:, 1]) / (HELD + FREE)); V = [W * (1 - free)[:, None]]
    for k, (_, l, h) in enumerate(c):
        own = [np.ones(len(P)), *(_soft((y + .02 - P[:, 1]) / .06) for y in h[1:]), np.zeros(len(P))]; V.append(np.stack([(own[j] - own[j + 1]).clip(0) for j in range(len(l))], 1) * (share[:, k] * free)[:, None])
    V = np.concatenate(V, 1); least = np.sort(V, 1)[:, -4][:, None]; V = np.where(V < least, 0, V); return names, V / V.sum(1, keepdims=True)       # four bones for a point
