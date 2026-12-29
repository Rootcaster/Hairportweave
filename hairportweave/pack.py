"""The mod that is open, as the shared library expects it."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from . import config, hair, mdl, mod
from .mod import FOLDER, carriers, norm
from .language import txt
NAMES = {}


def packs_inside(f):
    """Packs in a .zip, without unpacking anything. [None]: the .zip is itself a pack."""
    with ZipFile(f) as z: return [None] if 'meta.json' in {norm(n) for n in z.namelist()} else mod.packs_in(z)


def repaired(raw, race):
    """Hairstyles converted by version 0.1.0 have no boxes around their bones, and the second place of their pictures is empty."""
    meshes, extra = mdl.read(raw); empty = not any(any(x) for x in extra['bonebb'].values()); flat = [m for m in meshes if m.vc and m.el(4) and m.el(4)[2] == 3 and not m.get(4)[:, 2:].any()]
    if not empty and not flat: return raw
    for m in flat: uv = m.get(4); m.set(4, np.c_[uv[:, :2], uv[:, :2]])
    return mdl.write(meshes, (hair.boxes(race, 9) if empty else None) or extra['bonebb'])


class Pack(mod.Mod):
    def read(self, n):
        b = super().read(n)
        if n in self.added or not n.endswith('.mdl') or Path(self.path).resolve().parent != config.CONVERTED.resolve(): return b
        known = self.__dict__.setdefault('repaired', {})
        if n not in known: known[n] = repaired(b, Path(n).stem)
        return known[n]
    def __init__(self, path, member=None):
        super().__init__(path, member); self.pack_path = str(path); self.internal = member; self.found = self.contents()
        if not (self.found['hair'] or self.found['makeup'] or self.found['tattoo']): raise ValueError(txt('Face paints already work for every race: there is nothing to convert in this mod.') if self.found['paint'] else txt('This mod contains no hairstyle, no makeup and no tattoo that {name} knows.', name='Hairportweave'))
