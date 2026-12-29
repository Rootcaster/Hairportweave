"""The Sims 4 (.package, DBPF version 2). Everything here was read from the bytes of real files; the sizes come from the file, so check them before use.

A .package holds one sheet per colour (CASP), which gives the meshes (GEOM) of each distance, the region map (which mesh is the whole hair, and which ones are flattened below a hat), and the picture of the strands (RLE2)."""
import io, struct, zlib
from pathlib import Path
import numpy as np
from ..language import txt
from . import neutral
SHEET, GEOM, REGIONS, PICTURE, THUMBNAIL = 0x034AEECB, 0x015A1849, 0xAC16FBEC, 0x3453CF95, 0x3C1AF1F2
SIZES = {(1, 1, 12): '<f4', (2, 1, 12): '<f4', (3, 1, 8): '<f4', (4, 2, 4): 'u1', (5, 2, 4): 'u1'}


def _hash(name):
    h = 0x811C9DC5
    for c in name.lower().encode(): h = (h * 0x01000193 & 0xffffffff) ^ c
    return h
HEAD, NECK, CHEST = 'j_kao', 'j_kubi', 'j_sebo_c'
BONES = {_hash('b__Head__'): HEAD, _hash('b__Neck__'): NECK, _hash('b__Spine2__'): CHEST, _hash('b__ROOT_bind__'): HEAD}


class Package:
    def __init__(self, f):
        self.f = Path(f)
        with open(self.f, 'rb') as o:
            h = o.read(96)
            if len(h) < 96 or h[:4] != b'DBPF' or h[4] != 2: raise ValueError(txt('This file is not a package of The Sims 4.'))
            n, small, size, at = *struct.unpack_from('<II', h, 36), struct.unpack_from('<I', h, 44)[0], struct.unpack_from('<Q', h, 64)[0]
            o.seek(at or small); b = o.read(size)
        try: self.items = self._index(b, n)
        except struct.error: raise ValueError(txt('This package is damaged or incomplete.')) from None
    def _index(self, b, n):
        flags, = struct.unpack_from('<I', b, 0); p = 4; same = {}
        for k in range(3):
            if flags >> k & 1: same[k], = struct.unpack_from('<I', b, p); p += 4
        r = {}
        for _ in range(n):
            v = []
            for k in range(3):
                if k in same: v.append(same[k])
                else: v.append(struct.unpack_from('<I', b, p)[0]); p += 4
            low, at, size, whole = struct.unpack_from('<4I', b, p); p += 16; packed = 0
            if size >> 31: packed, = struct.unpack_from('<H', b, p); p += 4
            r[v[0], v[1], v[2] << 32 | low] = at, size & 0x7fffffff, whole, packed
        return r
    def read(self, key):
        at, size, whole, packed = self.items[key]
        with open(self.f, 'rb') as o: o.seek(at); b = o.read(size)
        if packed == 0x5A42:
            z = zlib.decompressobj(); r = z.decompress(b, whole)       # never more than announced
        elif packed == 0: r = b
        else: raise ValueError(txt('This package is compressed in a way that is not known yet.'))
        if len(r) != whole: raise ValueError(txt('This package is damaged or incomplete.'))
        return r
    def of(self, kind): return [k for k in self.items if k[0] == kind]
    def thumbnail(self):
        """JPEG picture made by the author, or None."""
        k = max(self.of(THUMBNAIL), key=lambda k: self.items[k][2], default=None); return self.read(k) if k else None


# ---------- sheet of a colour
class Sheet:
    """levels: meshes of each distance, the nearest first. picture, regions: keys, or None."""
    def __init__(self, d):
        end = struct.unpack_from('<I', d, 4)[0] + 8; n = d[end]; keys = [(t, g, i) for i, g, t in (struct.unpack_from('<QII', d, end + 1 + 16 * k) for k in range(n))]; best = None
        for p in range(80, end):       # the fields before this list change from one version of the game to the next: the list is recognised by its content
            q = self._levels(d, p, end, keys)
            if q and (best is None or len(q[0]) > len(best[0])): best = q
        if not best: raise ValueError(txt('No hairstyle was found in this file.'))
        self.levels, q = best; q += 1 + d[q]; at = lambda k, kind: keys[d[q + k]] if d[q + k] < n and keys[d[q + k]][0] == kind else None; self.picture, self.regions = at(0, PICTURE), at(3, REGIONS)
    @staticmethod
    def _levels(d, p, end, keys):
        n = d[p]; q = p + 1; r = []
        if not 1 <= n <= 8: return None
        for k in range(n):
            if q + 6 > end or d[q] != k or d[q + 5] > 6: return None
            q += 6 + 12 * d[q + 5]
            if q >= end or not d[q] or q + 1 + d[q] > end: return None
            l = d[q + 1:q + 1 + d[q]]; q += 1 + d[q]
            if any(i >= len(keys) or keys[i][0] != GEOM for i in l): return None
            r.append([keys[i] for i in l])
        return r, q


def _whole(package, sheet):
    """Meshes of the nearest level, without those that only serve below a hat."""
    near = [k for k in sheet.levels[0] if k in package.items]
    if not sheet.regions or sheet.regions not in package.items: return near
    d = package.read(sheet.regions); best = {}
    try:
        n, = struct.unpack_from('<I', d, 48); p = 52
        for _ in range(n):
            region, layer, _, m = struct.unpack_from('<IfBI', d, p); p += 13; l = [struct.unpack_from('<8xII', d, p + 16 * k) for k in range(m)]; p += 16 * m
            if region not in best or layer > best[region][0]: best[region] = layer, l
    except struct.error: return near
    top = {k for _, l in best.values() for k in l}; return [k for k in near if k[:2] in top] or near


# ---------- mesh
def _mesh(d):
    i = d.index(b'GEOM', 0, 256); version, tail, tail_size, shader = struct.unpack_from('<4I', d, i + 4); p = i + 20
    if version not in (5, 12, 13, 14, 15): raise ValueError(txt('This hairstyle uses a version of the meshes that is not known yet ({n}).', n=version))
    if shader: p += 4 + struct.unpack_from('<I', d, p)[0]
    _, _, count, fields = struct.unpack_from('<4I', d, p); p += 16; layout = [struct.unpack_from('<IIB', d, p + 9 * k) for k in range(fields)]; p += 9 * fields; width = sum(f[2] for f in layout); V = np.frombuffer(d, 'u1', count * width, p).reshape(count, width); p += count * width; got = {}; o = 0
    for f in layout:
        if f in SIZES and f[0] not in got: got[f[0]] = V[:, o:o + f[2]].copy().view(SIZES[f])
        o += f[2]
    if any(k not in got for k in (1, 3)): raise ValueError(txt('This hairstyle uses a version of the meshes that is not known yet ({n}).', n=version))
    _, size, n = struct.unpack_from('<IBI', d, p); T = np.frombuffer(d, f'<u{size}', n, p + 9).reshape(-1, 3).astype(np.int64)
    if n and T.max() >= count: raise ValueError(txt('This package is damaged or incomplete.'))
    end = i + 12 + tail; bones = []
    for n in range(1, 81):       # the list of the bones is the last one before the keys
        if struct.unpack_from('<I', d, end - 4 * n - 4)[0] == n: bones = list(struct.unpack_from(f'<{n}I', d, end - 4 * n)); break
    return dict(P=got[1].astype(float), N=got.get(2, got[1]).astype(float), UV=got[3].astype(float), T=T, I=got.get(4), W=got.get(5), bones=bones)


def _weights(m):
    """On the three bones that every race of FFXIV has: head, neck, top of the back."""
    n = len(m['P']); W = np.zeros((n, 3)); names = [BONES.get(b) for b in m['bones']]
    if m['I'] is not None and m['W'] is not None and names:
        for k in range(4):
            for j, b in enumerate(names):
                if b: W[:, (HEAD, NECK, CHEST).index(b)] += np.where(m['I'][:, k] == j, m['W'][:, k] / 255., 0)
    lost = W.sum(1) < .05; W[lost] = 1, 0, 0; return W / W.sum(1, keepdims=True)


# ---------- picture
def _picture(d):
    """RLE2 -> RGBA. The blocks are those of DXT5; the empty and the opaque ones are only counted."""
    if d[:4] == b'DDS ': from PIL import Image; return np.asarray(Image.open(io.BytesIO(d)).convert('RGBA'))
    if d[:8] != b'DXT5RLE2': raise ValueError(txt('The picture of this hairstyle is stored in a way that is not known yet.'))
    w, h, mips = struct.unpack_from('<3H', d, 8); at = struct.unpack_from('<5i', d, 16); orders = np.frombuffer(d, '<u2', (at[1] if mips == 1 else struct.unpack_from('<i', d, 36)[0]) // 2 - at[0] // 2, at[0]); kind = np.repeat(orders & 3, orders >> 2); total = ((w + 3) // 4) * ((h + 3) // 4)
    if len(kind) < total: raise ValueError(txt('This package is damaged or incomplete.'))
    kind = kind[:total]; out = np.zeros((total, 16), 'u1'); half, full = kind == 1, kind == 2; drawn = half | full; n, m = int(drawn.sum()), int(half.sum()); take = lambda o, size, count: np.frombuffer(d, 'u1', size * count, o).reshape(count, size)
    out[drawn, 8:12] = take(at[1], 4, n); out[drawn, 12:16] = take(at[2], 4, n); out[half, 0:2] = take(at[3], 2, m); out[half, 2:8] = take(at[4], 6, m); out[full, :2] = 255
    from PIL import Image
    b = b'DDS ' + struct.pack('<7I', 124, 0x81007, h, w, total * 16, 0, 1) + bytes(44) + struct.pack('<II4s5I', 32, 4, b'DXT5', 0, 0, 0, 0, 0) + struct.pack('<5I', 0x1000, 0, 0, 0, 0); return np.asarray(Image.open(io.BytesIO(b + out.tobytes())).convert('RGBA'))


FRAME = np.array([0, 1.76, -.01]), {'0201': ((.812, .78, .747), (0, 1.5505, .0113)), '0101': ((.833, .79, .808), (0, 1.6624, .0083))}       # the head of The Sims 4, measured on the roots of twenty hairstyles: 1.2 mm of median distance from the skull


def _best(p, sheets):
    """Among some colours, the one whose strands are the most visible: neither black nor white."""
    def detail(k): a = _picture(p.read(k))[::3, ::3].astype(float); L = a[..., :3].mean(-1)[a[..., 3] > 200]; return np.percentile(L, 90) - np.percentile(L, 10) if len(L) else -1
    l = list(dict.fromkeys(s.picture for s in sheets)); l = l[::max(len(l) // 7, 1)]; return max(l, key=detail) if len(l) > 1 else l[0]


def convert(f, dest, say):
    from . import fit
    say(txt('Reading the hairstyle…')); return fit.write(read(f), FRAME, dest, say)


def read(f):
    """The hairstyle as every game gives it: see neutral.py."""
    try: return _read(f)
    except (struct.error, zlib.error, IndexError): raise ValueError(txt('This package is damaged or incomplete.')) from None
def _read(f):
    p = Package(f); sheets = p.of(SHEET)
    if not sheets or not p.of(GEOM): raise ValueError(txt('No hairstyle was found in this file.'))
    every = [s for k in sheets if (s := Sheet(p.read(k))).picture in p.items]
    if not every: raise ValueError(txt('The picture of this hairstyle is not in this file.'))
    s = every[0]; parts = []
    for k in _whole(p, s):
        m = _mesh(p.read(k))
        if len(m['T']): parts.append(neutral.Part(m['P'], m['N'], m['UV'], m['T'], (HEAD, NECK, CHEST), _weights(m)))
    if not parts: raise ValueError(txt('No hairstyle was found in this file.'))
    return neutral.Hair(Path(f).stem, parts, _picture(p.read(_best(p, [x for x in every if x.levels == s.levels]))))
def thumbnail(f): return Package(f).thumbnail()
