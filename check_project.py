"""Readers, placing and packs, on made-up files: nothing of any game is needed. python check_project.py"""
import json, os, re, struct, sys, tempfile, unittest, zipfile, zlib
from pathlib import Path
from unittest.mock import patch
HOME = tempfile.TemporaryDirectory(); os.environ['HAIRPORTWEAVE_HOME'] = HOME.name; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from hairportweave import dye, config, games, language, mdl, mod, retouch, textures, updates
from hairportweave.games import fit, neutral, sims4, strands
D = Path(HOME.name)


def package(name, items, flag=0x5A42):
    """A made-up package: {(kind, group, instance): bytes}."""
    f = D / name; body, index = b'', struct.pack('<I', 0)
    for (t, g, i), b in items.items(): z = zlib.compress(b) if flag == 0x5A42 else b; index += struct.pack('<IIIIIIIHH', t, g, i >> 32, i & 0xffffffff, 96 + len(body), len(z) | 1 << 31, len(b), flag, 1); body += z
    h = bytearray(96); h[:4] = b'DBPF'; struct.pack_into('<I', h, 4, 2); struct.pack_into('<II', h, 36, len(items), 0); struct.pack_into('<I', h, 44, len(index)); struct.pack_into('<Q', h, 64, 96 + len(body)); f.write_bytes(bytes(h) + body + index); return f
def mesh(P, N, UV, T, bones):
    V = np.concatenate([np.asarray(P, '<f4').view('u1').reshape(-1, 12), np.asarray(N, '<f4').view('u1').reshape(-1, 12), np.asarray(UV, '<f4').view('u1').reshape(-1, 8), np.tile(np.array([0, 0, 0, 0, 255, 0, 0, 0], 'u1'), (len(P), 1))], 1)
    b = struct.pack('<4I', 0, 0, len(P), 5) + b''.join(struct.pack('<IIB', *x) for x in ((1, 1, 12), (2, 1, 12), (3, 1, 8), (4, 2, 4), (5, 2, 4))) + V.tobytes() + struct.pack('<IBI', 1, 2, len(T) * 3) + np.asarray(T, '<u2').tobytes() + struct.pack(f'<I{len(bones)}I', len(bones), *bones)
    return bytes(44) + b'GEOM' + struct.pack('<4I', 14, len(b) + 8, 0, 0) + b
def sheet(keys):
    b = bytes(80) + bytes([1, 0]) + bytes(4) + bytes([0, 1, 0]) + bytes([0]) + bytes([1, 0, 0, 0, 0, 0, 0]); return struct.pack('<II', 46, len(b)) + b + bytes([len(keys)]) + b''.join(struct.pack('<QII', i, g, t) for t, g, i in keys)
def picture():
    """Eight blocks by eight: opaque on the left, empty on the right, in the way of the game."""
    orders = b''.join(struct.pack('<HH', 4 << 2 | 2, 4 << 2) for _ in range(8)); at = [40]; [at.append(at[-1] + n) for n in (len(orders), 32 * 4, 32 * 4, 0)]
    return b'DXT5RLE2' + struct.pack('<4H', 32, 32, 1, 0) + struct.pack('<5i', *at) + bytes(4) + orders + struct.pack('<HH', 0xffff, 0) * 32 + bytes(4) * 32
GEO, PIC, CAS = (sims4.GEOM, 0, 1 << 40 | 7), (sims4.PICTURE, 0, 8), (sims4.SHEET, 0, 9)
def hairstyle(name='hair.package', **k): return package(name, {CAS: sheet([GEO, PIC]), GEO: mesh([[0, 1.8, 0], [.1, 1.8, 0], [0, 1.7, .1]], [[0, 0, 1]] * 3, [[0, 0], [.1, 0], [0, .1]], [[0, 1, 2]], [sims4._hash('b__Neck__')]), PIC: picture()}, **k)


class English(unittest.TestCase):
    def setUp(self): self.addCleanup(language.choose, language.code()); language.choose('en')


class Sims4(English):
    def test_read(self):
        for flag in (0x5A42, 0):
            h = sims4.read(hairstyle(flag=flag)); p, = h.parts; self.assertEqual((h.name, len(p.P), p.T.tolist(), h.picture.shape), ('hair', 3, [[0, 1, 2]], (32, 32, 4))); np.testing.assert_allclose(p.P[1], [.1, 1.8, 0], atol=1e-6)
            self.assertEqual((h.picture[..., 3][:, :16].min(), h.picture[..., 3][:, 16:].max()), (255, 0)); self.assertTrue((p.W[:, p.bones.index(sims4.NECK)] == 1).all())
    def test_other_files(self):
        f = D / 'text.package'; f.write_bytes(b'hello' * 50); self.assertRaisesRegex(ValueError, 'not a package', sims4.read, f); self.assertRaisesRegex(ValueError, 'No hairstyle', sims4.read, package('empty.package', {(1, 2, 3): b'x'}))
        self.assertRaisesRegex(ValueError, 'not known yet', sims4.read, hairstyle('odd.package', flag=0xFFFF))
    def test_damaged(self):
        b = hairstyle().read_bytes()
        for n in range(97, len(b), 37):
            f = D / 'cut.package'; f.write_bytes(b[:n]); self.assertRaises(ValueError, sims4.read, f)
    def test_thumbnail(self): self.assertIsNone(sims4.thumbnail(hairstyle())); self.assertEqual(sims4.thumbnail(package('t.package', {(sims4.THUMBNAIL, 0, 1): b'picture'})), b'picture')


class Strands(English):
    def test_window(self):
        rng = np.random.default_rng(1); self.assertEqual(strands.window(rng.random((5000, 2)) * (.5, .25)), ((0, 0), (.5, .25))); self.assertEqual(strands.window(rng.random((5000, 2))), ((0, 0), (1, 1)))
        a = np.zeros((64, 64, 4), 'u1'); a[:16, :32] = 9; self.assertEqual(strands.crop(a, ((0, 0), (.5, .25))).shape, (16, 32, 4)); self.assertTrue((strands.crop(a, ((0, 0), (.5, .25))) == 9).all())
    def test_maps(self):
        """The opacity stays in place, and the light of the strands goes to the mask."""
        x = np.arange(1024); a = np.zeros((1024, 1024, 4), 'u1'); a[..., :3] = (60 + 60 * (x // 64 % 2))[None, :, None]; a[:, :512, 3] = 255; n, m = (np.asarray(textures.decode(t, 4096)).astype(int) for t in strands.maps(a))
        self.assertGreater(n[:, :500, 3].min(), 240); self.assertLess(n[:, 524:, 3].max(), 15); self.assertGreater(m[500, 96, 3], m[500, 32, 3] + 40)


class Packs(English):
    def test_split(self):
        """More points than a mesh of FFXIV can hold: several meshes, the same triangles."""
        n = 100; P = np.random.default_rng(2).random((n * 3, 3)); T = np.arange(n * 3).reshape(-1, 3); p = neutral.Part(P, P, P[:, :2], T, ('j_kao',), np.ones((n * 3, 1))); l = fit._split(p, 60); self.assertTrue(len(l) > 1 and all(len(q.P) <= 60 for q in l)); np.testing.assert_array_equal(np.concatenate([q.P[q.T] for q in l]), P[T])
    def test_whole_conversion(self):
        """From a made-up package to a pack that can be read again, with a made-up material and without the heads of the game."""
        names = b'chara/a_norm.tex\0hair.shpk\0\0'; raw = struct.pack('<IHHHHBBBB', 0x1030000, 0, 0, len(names), names.index(b'hair.shpk'), 1, 0, 0, 0) + bytes(4) + names + struct.pack('<4HI', 0, 0, 0, 0, 1); said = []
        with patch.object(fit.sqpack, 'read', lambda k: raw), patch.object(fit, 'lift', lambda P, T, race: P): sims4.convert(hairstyle('My hair.package'), D / 'made.pmp', said.append)
        m = mod.Mod(D / 'made.pmp'); self.assertEqual(m.contents()['hair'], {fit.NUMBER: {'0101', '0201'}}); self.assertEqual(m.title, 'My hair'); self.assertTrue(said)
        r = mdl.read(m.first(fit.hair.key('0201', fit.NUMBER))); self.assertTrue(r)
    def test_second_colour(self):
        """Left is on the positive side, inverting swaps the halves, the brush adds and removes, and strands that were not rubbed keep the picture."""
        P = np.array([[x, y, 0.] for x in (-.05, .05) for y in (0, .01, .02, .28, .29, .3)]); T = np.array([[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11]]); go = lambda mode, swap=False, touched=(): dye.amounts(P, T, np.zeros(12), touched, mode, swap).tolist(); top = dye.STEPS
        self.assertEqual(go('left'), [0, 0, top, top]); self.assertEqual(go('right'), go('left', True)); self.assertEqual(go('tips'), [top, 0, top, 0]); self.assertEqual(go('strands'), [dye.OWN] * 4); self.assertEqual(go('strands', True), [dye.INVERTED] * 4)
        w = np.repeat([1., 0, 0, 0], 3); self.assertEqual(go('strands', touched=[(w, False)]), [top] + [dye.OWN] * 3); self.assertEqual(go('strands', touched=[(w, False), (w, True)]), [0] + [dye.OWN] * 3)
    def test_second_plan(self):
        """The second plan of the picture repeats the first one, as in every hairstyle of the game."""
        names = b'chara/a_norm.tex\0hair.shpk\0\0'; raw = struct.pack('<IHHHHBBBB', 0x1030000, 0, 0, len(names), names.index(b'hair.shpk'), 1, 0, 0, 0) + bytes(4) + names + struct.pack('<4HI', 0, 0, 0, 0, 1)
        with patch.object(fit.sqpack, 'read', lambda k: raw), patch.object(fit, 'lift', lambda P, T, race: P): sims4.convert(hairstyle('Plan.package'), D / 'plan.pmp', lambda t: None)
        for m in mdl.read(mod.Mod(D / 'plan.pmp').first(fit.hair.key('0201', fit.NUMBER)))[0]: uv = m.get(4); np.testing.assert_array_equal(uv[:, :2], uv[:, 2:]); np.testing.assert_array_equal(uv[:, :2], m.get(4, 1)[:, :2])
    def test_first_version_packs(self):
        """Hairstyles converted by version 0.1.0 get the boxes and the second place that they did not have; the others are read as they are."""
        from hairportweave import pack
        names = b'chara/a_norm.tex\0hair.shpk\0\0'; raw = struct.pack('<IHHHHBBBB', 0x1030000, 0, 0, len(names), names.index(b'hair.shpk'), 1, 0, 0, 0) + bytes(4) + names + struct.pack('<4HI', 0, 0, 0, 0, 1)
        with patch.object(fit.sqpack, 'read', lambda k: raw), patch.object(fit, 'lift', lambda P, T, race: P): sims4.convert(hairstyle('Old.package'), D / 'old.pmp', lambda t: None)
        box = b'\1' * 32; new = mdl.read(mod.Mod(D / 'old.pmp').first(fit.hair.key('0201', fit.NUMBER)))[0]; bones = {b: box for m in new for b in m.bones}; good = mdl.write(new, bones)
        for m in new: uv = m.get(4); uv[:, 2:] = 0; m.set(4, uv)
        with patch.object(pack.hair, 'boxes', lambda r, n: bones):
            self.assertIs(pack.repaired(good, '0201'), good); l, extra = mdl.read(pack.repaired(mdl.write(new), '0201'))
        self.assertEqual(set(extra['bonebb'].values()), {box}); [np.testing.assert_array_equal(m.get(4)[:, :2], m.get(4)[:, 2:]) for m in l]
    def test_faces_left_alone(self):
        """A hairstyle pack never replaces a face, even without the ears of the Miqo'te: the player may wear a face from another mod."""
        m = type('Pack', (), dict(group=lambda *a, **k: self.fail('nothing to add for the Miqo\'te')))(); mod.ears_group(m, [])
    def test_games(self): self.assertEqual([g.key for g in games.GAMES if g.ready], ['sims4']); self.assertTrue(all(callable(g.reader().convert) for g in games.GAMES if g.ready))
    def test_eraser(self):
        """It takes the colour off the triangle under it, however large, and nothing further; the older corrections give what they gave."""
        P = np.array([[0, 1, 0], [.1, 1, 0], [0, 1.1, 0], [.1, 1.1, 0], [.3, 1, 0], [.4, 1, 0], [.3, 1.1, 0]], float); T = np.array([[0, 1, 2], [1, 3, 2], [4, 5, 6]]); H = retouch.Hair([(P, T)], '0201'); top = dye.STEPS
        def go(l, *mode): Q, kept = H.replay(json.loads(json.dumps(l))); self.assertTrue(kept.all()); np.testing.assert_array_equal(Q, P); return H.dyed(H.touched, *mode)[0].tolist()
        rub = dict(tool='undye', path=[[.03, 1.03, 0]], r=.005, amount=100.); full = dict(tool='dye', path=[[.05, 1.05, 0]], r=1, amount=100.)
        self.assertEqual(go([rub], 'none', True), [0, top, top]); self.assertEqual(go([{**rub, 'mirror': True}], 'none', True), [0, top, top]); self.assertEqual(go([rub]), [0, dye.OWN, dye.OWN]); self.assertEqual(go([full, rub]), [0, top, top]); self.assertEqual(go([rub, full]), [top] * 3)
        self.assertEqual(go([{**rub, 'tool': 'dye', 'off': True}], 'none', True), [top] * 3); self.assertEqual(go([{**rub, 'path': [[.03, 1.03, .02]]}], 'none', True), [top] * 3); self.assertFalse(dye.plain('strands', False, [rub]))
    def test_bucket(self):
        """Sewn in one piece, the strands are parted by the seams of the picture; a double layer goes with its strand; the other side only when it is asked for."""
        P = np.array([[x + d, y, 0] for x in (.02, -.08) for d in (0, .02, .02, .04) for y in (1, 1.1)], float); one = np.array([[0, 1, 2], [1, 3, 2], [4, 5, 6], [5, 7, 6]]); T = np.concatenate([one, one + 8, one[:2, ::-1]]); UV = np.zeros((16, 2)); UV[:, 0] = np.repeat([.1, .2, .5, .6] * 2, 2); UV[:, 1] = np.tile([0, .5], 8)
        P2, UV2 = np.r_[P, P[:4]], np.r_[UV, UV[:4] + .3]; T[8:] = one[:2, ::-1] + 16; H = retouch.Hair([(P2, T)], '0201', None, [UV2]); self.assertEqual(len(np.unique(H.strands())), 4); top = dye.STEPS
        def go(l, *mode): H.replay(json.loads(json.dumps(l))); return H.dyed(H.touched, *mode)[0].tolist()
        a = dict(tool='fill', at=[.03, 1.05, 0], amount=100.); self.assertEqual(go([a], 'none'), [top] * 2 + [0] * 6 + [top] * 2); self.assertEqual(go([{**a, 'off': True}], 'none', True), [0] * 2 + [top] * 6 + [0] * 2); self.assertEqual(go([a]), [top] * 2 + [dye.OWN] * 6 + [top] * 2)
        self.assertEqual(go([{**a, 'mirror': True}], 'none'), [top] * 2 + [0] * 4 + [top] * 4); self.assertEqual(go([{**a, 'at': [.5, 1, 0]}], 'none'), [0] * 10); self.assertEqual(go([a, {**a, 'off': True}], 'none'), [0] * 10); self.assertFalse(dye.plain('strands', False, [a]))
    def test_brushes_follow_the_mouse(self):
        from hairportweave import own, retouch
        self.assertEqual(set(own.BRUSHES), set(retouch.RUBBED))
    def test_combined_pack_and_forget(self):
        from hairportweave import project as hp, races
        names = b'chara/a_norm.tex\0hair.shpk\0\0'; raw = struct.pack('<IHHHHBBBB', 0x1030000, 0, 0, len(names), names.index(b'hair.shpk'), 1, 0, 0, 0) + bytes(4) + names + struct.pack('<4HI', 0, 0, 0, 0, 1)
        config.CONVERTED.mkdir(parents=True, exist_ok=True); config.PROJECTS.mkdir(parents=True, exist_ok=True)
        files = []
        with patch.object(fit.sqpack, 'read', lambda k: raw), patch.object(fit, 'lift', lambda P, T, race: P), patch.object(races, 'move', lambda P, W, b, a, c: (P, np.tile(np.eye(3), (len(P), 1, 1)))):
            for tag in ('CutA', 'CutB'):
                pmp = config.CONVERTED / f'{tag}.pmp'; sims4.convert(hairstyle(f'{tag}.package'), pmp, lambda t: None)
                pr = hp.Project(pmp); pr.name = tag; files.append(pr.save_project())
            out = D / 'combined.pmp'; dest, _ = hp.export_combined(files, 115, 'My cuts', out)
        cm = mod.Mod(dest); self.assertEqual(cm.title, 'My cuts')
        self.assertEqual([o['Name'] for o in cm.groups[0]['Options']], ['CutA', 'CutB'])
        self.assertIn(fit.hair.key('0201', 115), {mod.norm(k) for k in cm.groups[0]['Options'][0]['Files']})
        hp.forget(files[0]); self.assertFalse((config.CONVERTED / 'CutA.pmp').exists()); self.assertTrue((config.CONVERTED / 'CutB.pmp').exists())


class Version(unittest.TestCase):
    def test_notes_of_this_version(self):
        """Every version has its patch notes in the three languages, shown by GitHub on its page, and its place in the changelog and in the application sheet."""
        d = Path(__file__).parent; s = (d / 'packaging' / 'release_notes.md').read_text(encoding='utf-8'); self.assertEqual(s.splitlines()[0], f'# Patch notes · {config.VERSION}'); self.assertIsNotNone(updates.version_key(config.VERSION))
        for l in ('English', 'Français', 'Deutsch'): self.assertIn('\n- ', s.split(f'\n## {l}\n')[1].split('\n## ')[0], l)
        self.assertIn(f'version="{config.VERSION.replace("-", "~")}"', (d / 'packaging' / 'io.github.rootcaster.Hairportweave.metainfo.xml').read_text(encoding='utf-8'))
        c = (d / 'CHANGELOG.md').read_text(encoding='utf-8'); self.assertEqual(re.findall(r'(?m)^## \[(\d[^]]*)\]', c)[0], config.VERSION); self.assertIn(f'\n[{config.VERSION}]: ', c)


if __name__ == '__main__': unittest.main()
