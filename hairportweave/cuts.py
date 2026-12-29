"""Hairstyles that the game offers when a character is created, with their pictures."""
import struct
from functools import lru_cache
import numpy as np
from . import hair, races, sqpack, textures
TRIBES = {1: 1, 2: 3, 3: 5, 4: 5, 5: 11, 6: 11, 7: 7, 8: 7, 9: 9, 10: 9, 11: 13, 12: 13, 13: 15, 14: 15, 15: 17, 16: 17}       # as in the folders of the characters
SHAPES = {2: 'b', 3: 'B', 4: 'h', 5: 'H', 6: 'i', 7: 'I'}


def _rows(sheet):
    b = sqpack.read(f'exd/{sheet}.exh'); _, _, size, columns, pages, langs = struct.unpack_from('>4sHHHHH', b, 0); c = [struct.unpack_from('>HH', b, 32 + 4 * i) for i in range(columns)]; p = 32 + 4 * columns; end = '' if b[p + 8 * pages] == 0 else '_en'
    for s in (struct.unpack_from('>II', b, p + 8 * i)[0] for i in range(pages)):
        d = sqpack.read(f'exd/{sheet}_{s}{end}.exd')
        for i in range(struct.unpack_from('>I', d, 8)[0] // 8): n, o = struct.unpack_from('>II', d, 32 + 8 * i); yield n, d[o + 6:o + 6 + size], c


@lru_cache(1)
def table():
    """{race: {hairstyle: number of its picture}}. Empty if the game stores it in another way after an update."""
    r = {}
    try:
        cuts = {n: tuple(struct.unpack_from('>' + SHAPES[t], d, o)[0] for t, o in c[:2]) for n, d, c in _rows('CharaMakeCustomize')}
        for _, d, c in _rows('HairMakeType'):
            o = [x for _, x in c]; tribe, woman = struct.unpack_from('>i', d, o[1])[0], d[o[2]]; race = f'{TRIBES[tribe] + woman:02}01'; count = d[o[3 + 9 * 3]]       # nine lists side by side, the hairstyles first
            for i in range(count):
                n, picture = cuts.get(struct.unpack_from('>I', d, o[66 + 9 * i])[0], (0, 0))
                if n and races.exists(hair.key(race, n)): r.setdefault(race, {}).setdefault(n, picture)
        return r if set(r) == set(races.RACES) else {}
    except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error): return {}


@lru_cache(None)
def _there(race): return frozenset(table().get(race) or (n for n in range(1, 201) if races.exists(hair.key(race, n))))
def numbers(among):
    """Hairstyles that all these races have."""
    return sorted(frozenset.intersection(*map(_there, among))) if among else []


@lru_cache(None)
def picture(race, n):
    """RGBA, or None."""
    i = table().get(race, {}).get(n)
    if not i: return None
    try: return np.ascontiguousarray(np.asarray(textures.decode(sqpack.read(f'ui/icon/{i // 1000 * 1000:06}/{i:06}.tex'))))
    except (OSError, ValueError, TypeError, struct.error): return None
