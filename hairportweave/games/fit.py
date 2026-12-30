"""From a neutral hairstyle to a pack with this hairstyle on a head of FFXIV."""
import json, re
from zipfile import ZIP_DEFLATED, ZipFile
import numpy as np
from .. import geo, hair, mdl, races, sqpack
from ..language import txt
from . import strands, sway
NUMBER = 9       # hairstyle replaced at first: this one exists for every race
DECL = [(0, 0, 2, 0, 0), (0, 12, 8, 1, 0), (0, 16, 5, 2, 0), (1, 0, 2, 3, 0), (1, 12, 8, 6, 0), (1, 16, 8, 5, 0), (1, 20, 8, 7, 0), (1, 24, 3, 4, 0), (1, 40, 1, 4, 1)]       # with the direction of the strands (5)


def place(P, N, race, frame):
    """frame: centre of the head in the other game, and for each race the size and the new centre."""
    centre, heads = frame; size, to = heads[race]; size = np.asarray(size, float); return (P - centre) * size + to, geo.unit(N / size)


SHALLOW, OVER = .006, .0012
def lift(P, T, race):
    """The roots that would sink just below the skin come back above it. What goes deep was made to: it stays."""
    at = np.zeros(len(P)); way = np.zeros((len(P), 3))
    for f in hair._faces(race):
        e, d, i = hair._above(P, race, f); need = np.where(np.isfinite(e) & (e > -SHALLOW) & (e < OVER) & (d < .03), OVER - e, 0); m = need > at; at[m] = need[m]; way[m] = hair._head(race, f).N[np.maximum(i, 0)][m]
    if not at.any(): return P
    F = geo.Fabric(P, T); H = np.zeros(F.n); np.maximum.at(H, F.w, at); D = geo.unit(F.smooth_out(F.average(way * at[:, None]), 6)); return P + (D * F.slope(H, F.average(P), .25, 30)[:, None])[F.w]


def _mesh(p, race, frame, material, window, swings=False):
    P, N = place(p.P, p.N, race, frame); P = lift(P, p.T, race); (x, y), (w, h) = window; UV = (p.UV - (x, y)) / (w, h); B, hand = mdl.tangents(P, N, UV, p.T); byte = lambda a: np.clip(np.floor((a * .5 + .5) * 255 + .5), 0, 255); bones, W = p.bones, np.asarray(p.W)
    if swings: bones, W = sway.hold(P, W, bones, race)
    s0 = np.zeros((len(P), 20), 'u1'); s1 = np.zeros((len(P), 48), 'u1'); s0[:, :12] = P.astype('<f4').view('u1').reshape(-1, 12); s1[:, :12] = N.astype('<f4').view('u1').reshape(-1, 12); s1[:, 12:15] = s1[:, 16:19] = byte(B); s1[:, 15] = np.where(hand < 0, 0, 255); s1[:, 19:24] = 255; uv = np.zeros((len(P), 4), '<f4'); uv[:, :2] = uv[:, 2:] = UV; s1[:, 24:40] = uv.view('u1').reshape(-1, 16); s1[:, 40:48] = s1[:, 24:32]       # every hairstyle of the game repeats its plan there
    m = mdl.Mesh(material, DECL, [20, 48], [s0.tobytes(), s1.tobytes()], len(P), p.T, p.bones, [(0, len(p.T), [])]); m.set_weights(list(bones), W); return mdl.compact(m)


def _split(p, most=65000):
    """A mesh of FFXIV cannot have more than 65535 points."""
    if len(p.P) <= most: return [p]
    r = []; T = p.T
    while len(T):
        new = np.zeros(len(p.P), bool); first = np.full(len(p.P), len(T)); np.minimum.at(first, T.ravel(), np.repeat(np.arange(len(T)), 3)); count = np.cumsum(np.bincount(first, minlength=len(T) + 1)[:-1]); n = max(int(np.searchsorted(count, most, 'right')), 1); new[T[:n].ravel()] = True; at = np.cumsum(new) - 1; r.append(type(p)(p.P[new], p.N[new], p.UV[new], at[T[:n]], p.bones, p.W[new])); T = T[n:]
    return r


def write(h, frame, dest, say=lambda t: None):
    """h: neutral.Hair. The pack replaces hairstyle NUMBER of the Midlanders, women and men; the workshop does the rest."""
    say(txt('Preparing the strands…')); window = strands.window(np.concatenate([p.UV for p in h.parts])); normal, mask = strands.maps(strands.crop(h.picture, window)); files = {}; swinging = []; packed = {'normal.tex': normal, 'mask.tex': mask}; parts = [q for p in h.parts for q in _split(p)]; first = next(iter(frame[1])); swings = sway.long(np.concatenate([place(p.P, p.N, first, frame)[0] for p in parts]), first)
    for race in frame[1]:
        say(txt('Placing the hairstyle: {race}', race=txt(races.RACES[race]))); own = races.owner(race, NUMBER); folder = f'chara/human/c{own}/obj/hair/h{NUMBER:04}'; name = f'c{own}h{NUMBER:04}_hir'; raw = sqpack.read(f'{folder}/material/v0001/mt_{name}_a.mtrl')
        if not raw: raise ValueError(txt('The files of the game could not be read. Check its folder in the settings.'))
        swinging += [race] * swings; packed[f'{race}.mdl'] = mdl.write([_mesh(p, race, frame, f'/mt_{name}_a.mtrl', window, swings) for p in parts], hair.boxes(race, NUMBER)); packed[f'{own}.mtrl'] = strands.two_sided(raw); files |= {hair.key(race, NUMBER): f'{race}.mdl', f'{folder}/material/v0001/mt_{name}_a.mtrl': f'{own}.mtrl', f'{folder}/texture/{name}_norm.tex': 'normal.tex', f'{folder}/texture/{name}_mask.tex': 'mask.tex'}
    with ZipFile(dest, 'w', ZIP_DEFLATED, compresslevel=2) as z:
        for n, b in packed.items(): z.writestr(n, b)
        z.writestr('meta.json', json.dumps(dict(FileVersion=3, Name=h.name, Author='', Description='', Version='1.0.0', Website='', ModTags=[]))); z.writestr('default_mod.json', json.dumps(dict(Name='', Priority=0, Files=files, FileSwaps={}, Manipulations=[dict(Type='Est', Manipulation=dict(**races.for_penumbra(r), SetId=NUMBER, Slot='Hair', Entry=sway.SKELETON)) for r in swinging])))
    return dest
