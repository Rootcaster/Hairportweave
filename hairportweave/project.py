"""A mod, what the user asked for, what is saved, and the pack made from it."""
import json, os, re, time
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from . import cuts, config, hair, makeup, mod, races, skin
from .language import txt
from .pack import FOLDER, Pack
_shared = None
def bodies():
    """Bodies of the user, read once for all the projects."""
    global _shared
    folder = config.read_data().get('mods') or ''
    if _shared is None or _shared.mods != folder: _shared = mod.Bodies(folder, config.DATA / 'plans')
    return _shared


class Item:
    """One thing that the mod changes. key: its name in the plan. sources: those it is made for. targets: [(title, [(label, target)])], what it can be given to."""
    def __init__(self, kind, key, sources, targets, number=None): self.kind, self.key, self.sources, self.targets, self.number = kind, key, sources, targets, number
    def title(self): return txt('Hairstyle {n}', n=self.number) if self.kind == 'hair' else txt('Makeup') if self.kind == 'makeup' else txt('Tattoo')
    def name(self, t):
        """A source or a target, in words."""
        if self.kind == 'hair': return txt(races.RACES[t])
        if self.kind == 'makeup': return txt('{race}, face {n}', race=txt(races.RACES[t[0]]), n=t[1])
        return f'{txt(skin.LABELS[t[0]])} · {txt(t[1])}'
    def two_sides(self, pack):
        """Is one side to be chosen, because it goes to skins that are the same on both sides?"""
        return any(skin.mirror(t[0]) for t in self.every()) if self.kind == 'tattoo' else self.kind == 'makeup' and any(pack.folded(*s) for s in self.sources)
    def every(self): return [t for _, l in self.targets for _, t in l]


def _faces(have):
    """Faces that do not have this makeup yet. Those that share the same texture are a single line."""
    owned = {makeup.paths(*x).get('base') for x in have}; r = []
    for c, title in races.RACES.items():
        l = {}
        for f in races.face_numbers(c):
            try: p = makeup.paths(c, f).get('base')
            except (ValueError, OSError, TypeError, KeyError): continue
            if p and p not in owned: l.setdefault(p, []).append(f)
        if l: r.append((txt(title), [(txt('Face {n}', n=', '.join(map(str, f))), (c, f[0])) for f in l.values()]))
    return r


class Project:
    name = ''       # given by the user to a copy of a project
    def __init__(self, pack_path, member=None, pack=None, title=None):
        self.pack = pack or Pack(pack_path, member); self.pack.title = title or self.pack.title; self.pack_path = str(pack_path); self.edits = []; self.pos = 0; self.exports = []; self.file_path = None; self.items = []; found = self.pack.found; self.missing = []
        if not found['hair']: raise ValueError(txt('No hairstyle was found in this file.'))
        for h, have in sorted(found['hair'].items()):
            left = list(races.RACES); self.items.append(Item('hair', f'hair:{h}', sorted(have), [(txt(t), l) for t, w in (('Women', True), ('Men', False)) if (l := [(txt(races.RACES[r]), r) for r in left if races.woman(r) == w])], h))
        if found['makeup']: have = sorted(found['makeup']); self.items.append(Item('makeup', 'makeup', have, _faces(have)))
        if found['tattoo']:
            usable = bodies().usable(); have = sorted(x for x in found['tattoo'] if x[0] in usable); self.missing = sorted({x[0] for x in found['tattoo']} - set(usable))
            if have: self.items.append(Item('tattoo', 'tattoo', have, [(txt(skin.LABELS[b]), l) for b, who in usable.items() if (l := [(txt(w), (b, w)) for w in who if (b, w) not in found['tattoo']])]))
        if not self.items: raise ValueError(txt('This tattoo is made for a body that is not in your Penumbra folder: {bodies}. Install it, then open the mod again.', bodies=', '.join(self.missing)))
    def title(self): return self.pack.title
    def item(self, key): return next(i for i in self.items if i.key == key)

    # ----- plan: {key: {'to': [targets], 'from': source or None, settings}}
    USUAL = dict(hair=dict(number=None, length=1., no_ears=True, colour='strands', swap=False, bare_cats=False, bare_viera=False, edits={}), makeup=dict(strength=1., whole=False, side=1, edits={}), tattoo=dict(strength=1., whole=False, side=1, edits={}))
    @property
    def plan(self): return self.edits[self.pos - 1]['plan'] if self.pos else {}
    def of(self, item): return {'to': list(item.sources), 'from': None, **self.USUAL[item.kind], **self.plan.get(item.key, {})}
    def record(self, what, item, **new):
        """One more step. The same setting moved several times in a row is a single step."""
        last = self.pos and self.edits[self.pos - 1]; same = last and what in ('Strength', 'Length') and (last['what'], last['item']) == (what, item.key) and time.time() - last.get('time', 0) < 2.5
        plan = {**self.plan, item.key: {**self.of(item), **new}}; self.edits = self.edits[:self.pos - bool(same)] + [dict(what=what, item=item.key, plan=plan, time=round(time.time(), 1))]; self.pos = len(self.edits)
    def undo(self):
        if self.pos: self.pos -= 1; return True
    def redo(self):
        if self.pos < len(self.edits): self.pos += 1; return True
    def chosen(self): return sum(len(self.of(i)['to']) for i in self.items)
    def changes(self): return self.chosen() or any(self.of(i).get('number') for i in self.items)

    # ----- where a target comes from
    def source(self, item, target):
        """The source chosen by the user, or the closest one."""
        s = self.of(item)['from']
        if s is not None: return tuple(s) if isinstance(s, list) else s
        if target in item.sources: return target
        if item.kind == 'makeup': return mod.nearest_face(item.sources, target)
        if item.kind == 'tattoo': return mod.nearest_skin(item.sources, target)
        return min(item.sources, key=lambda r: (races.woman(r) != races.woman(target), target not in hair.CATS and (r in hair.CATS) == self.of(item)['no_ears'], races.FAMILY(r) != races.FAMILY(target), r))
    def versions(self, item, source):
        """[(name of the option, file)] of a source."""
        r = []; seen = set()
        for g, o, k, n in self.pack.files():
            if n in seen: continue
            m = hair.KEY.match(k) if item.kind == 'hair' else mod.FACE.match(k) if item.kind == 'makeup' else skin.recognise(k)
            if m and ((m[1], int(m[2])) == (source, item.number) if item.kind == 'hair' else m[3] == 'base' and (m[1], int(m[2])) == source if item.kind == 'makeup' else tuple(m) == (*source, 'base')): seen.add(n); r.append((o.get('Name') if g else txt('Always on'), n))
        return [(t or txt('Without a name'), n) for t, n in r]

    # ----- saved
    def save_project(self):
        config.PROJECTS.mkdir(parents=True, exist_ok=True)
        if not self.file_path:
            b = re.sub(r'[^\w +-]+', ' ', self.pack.title).strip()[:60] or 'mod'; f = config.PROJECTS / f'{b}.json'; n = 2
            while f.exists(): f = config.PROJECTS / f'{b} {n}.json'; n += 1
            self.file_path = f
        d = dict(version=config.VERSION, title=self.pack.title, name=self.name, source=self.pack_path, member=self.pack.internal, edits=self.edits[:self.pos], redo=self.edits[self.pos:], exports=self.exports, date=time.strftime('%Y-%m-%d %H:%M')); config.write_whole(self.file_path, lambda w: w.write(json.dumps(d, ensure_ascii=False).encode())); return self.file_path
    @classmethod
    def open_project(c, file_path, say=lambda x: None):
        d = json.loads(Path(file_path).read_text(encoding='utf-8'))
        if not Path(d['source']).exists(): raise FileNotFoundError(2, txt('The original pack was moved or deleted'), d['source'])
        s = c(d['source'], d.get('member'), title=d['title']); s.name = d.get('name', ''); s.edits = d['edits'] + d.get('redo', []); s.pos = len(d['edits']); s.exports = d.get('exports', []); s.file_path = Path(file_path); known = {i.key: i for i in s.items}; real = lambda x: tuple(x) if isinstance(x, list) else x
        for e in s.edits:       # a body or an option may be gone since
            e['plan'] = {k: {**v, 'to': [t for t in map(real, v['to']) if t in known[k].every()], 'from': real(v['from']) if real(v['from']) in known[k].sources else None} for k, v in e['plan'].items() if k in known}
        return s
    def body_name(self): return 'Hairportweave'

    # ----- pack
    def _without(self, m, key): m.dropped = {*getattr(m, 'dropped', ()), key}
    def export_pack(self, dest, say=lambda x: None):
        """Everything of the mod, with what was asked for. self.notes: what the user should know."""
        if not self.changes(): raise ValueError(txt('Choose at least one race below the preview.'))
        m = Pack(self.pack_path, self.pack.internal); m.title = self.title(); total = self.chosen() + 1; n = 0; self.notes = []
        def step(t):
            nonlocal n; n += 1; say(t)
            if hasattr(say, 'fraction'): say.fraction = min(n / total, .98)
        for i in self.items:
            o = self.of(i); to = [t for t in i.every() if t in o['to']]; groups = {}
            fixes = {t: o['edits'][k] for t in to if (k := t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)) in o['edits']}
            for t in to: groups.setdefault(self.source(i, t), []).append(t)
            if i.kind == 'hair':
                h = i.number
                if o['number'] and o['number'] != h: mod.renumber(m, h, o['number']); h = o['number']
                for a in i.sources:       # races the user did not keep
                    if a not in to: self._without(m, hair.key(a, h))
                for a, l in groups.items():
                    still = [t for t, x in mod.add_races(m, h, a, l, o['length'], step, o['no_ears'], fixes, (o['colour'], o['swap']), not o['bare_cats']).items() if 'still' in x]
                    if still: self.notes.append(txt('{item}: some strands will not move on their own for {races}, which do not have their bones in the game.', item=i.title(), races=', '.join(txt(races.RACES[t]) for t in still)))
                mod.ears_group(m, [t for t in to if o['bare_viera'] and t in hair.VIERA])
                lost = [t for t in to if h not in cuts.numbers([t])]
                if lost: self.notes.append(txt('{races} do not have hairstyle {n} in the game: choose another one for them.', races=', '.join(txt(races.RACES[t]) for t in lost), n=h))
            elif i.kind == 'makeup':
                for a, l in groups.items(): mod.add_faces(m, l, a, o['whole'], o['strength'], o['side'], step, fixes)
            else:
                for a, l in groups.items():
                    empty = [t for t, x in mod.add_skins(m, l, bodies(), a, o['whole'], o['strength'], o['side'], step, fixes).items() if not x]
                    if empty: self.notes.append(txt('Nothing could be converted for: {items_list}', items_list=', '.join(i.name(t) for t in empty)))
                if any(skin.mirror(t[0]) for t in to): self.notes.append(txt('The Vanilla skin is the same on both sides: a tattoo made for one side appears on both.'))
        say(txt('Writing the pack…'))
        for _, o in m.options(): o['Files'] = {k: v for k, v in (o.get('Files') or {}).items() if mod.norm(k) not in getattr(m, 'dropped', ())}
        r = m.write(dest, f'{m.title} (Hairportweave)', f'Hairportweave {config.VERSION}'); self.exports.append(str(Path(r).absolute())); return r


# ---------- list of the projects
def created_packs(d):
    """Packs created from a saved project that still exist. Only files written by Hairportweave, never the original mod."""
    r = []
    for f in dict.fromkeys(d.get('exports') or []):
        try:
            if Path(f).resolve() == Path(d['source']).resolve(): continue
            with ZipFile(f) as z:
                if any(n.startswith(FOLDER) for n in z.namelist()): r.append(Path(f))
        except (OSError, BadZipFile): pass
    return r


def export_combined(files, number, title, dest, say=lambda x: None):
    """Combine several hairstyle projects into one Penumbra pack with a choice menu on hairstyle `number`."""
    import hashlib, shutil, tempfile
    from zipfile import ZIP_DEFLATED
    dest = Path(dest)
    if dest.exists(): raise ValueError(txt('This file already exists. Choose another name: a pack is never replaced.'))
    projects = [Project.open_project(f) for f in files]
    if len(projects) < 2: raise ValueError(txt('Choose at least two projects to combine.'))
    total = sum(max(p.chosen(), 1) for p in projects) + 1; done = 0; notes, options, packed, viera, used_names = [], [], {}, set(), set()
    def step(t):
        nonlocal done; done += 1; say(t)
        if hasattr(say, 'fraction'): say.fraction = min(done / total, .98)
    def keep_blob(raw, name):
        n = f'{FOLDER}{hashlib.md5(raw).hexdigest()[:10]}_{name}'; packed[n] = raw; return n.replace('/', '\\')
    for p in projects:
        i = next((x for x in p.items if x.kind == 'hair'), None)
        if i is None: continue
        o = p.of(i); to = [t for t in i.every() if t in o['to']] or list(i.sources); groups = {}
        fixes = {t: o['edits'][k] for t in to if (k := t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)) in o['edits']}
        for t in to: groups.setdefault(p.source(i, t), []).append(t)
        m = Pack(p.pack_path, p.pack.internal); h = i.number
        if number != h: mod.renumber(m, h, number); h = number
        dropped = {hair.key(a, h) for a in i.sources if a not in to}
        for a, l in groups.items():
            still = [t for t, x in mod.add_races(m, h, a, l, o['length'], step, o['no_ears'], fixes, (o['colour'], o['swap']), not o['bare_cats']).items() if 'still' in x]
            if still: notes.append(txt('{item}: some strands will not move on their own for {races}, which do not have their bones in the game.', item=p.name or p.title(), races=', '.join(txt(races.RACES[t]) for t in still)))
        lost = [t for t in to if h not in cuts.numbers([t])]
        if lost: notes.append(txt('{races} do not have hairstyle {n} in the game: choose another one for them.', races=', '.join(txt(races.RACES[t]) for t in lost), n=h))
        viera.update(t for t in to if o['bare_viera'] and t in hair.VIERA)
        opt_files, opt_manips = {}, []
        for _, opt in m.options():
            for k, v in (opt.get('Files') or {}).items():
                if mod.norm(k) in dropped or mod.norm(v) not in m.names: continue
                fn = m.names[mod.norm(v)]; opt_files[k] = keep_blob(m.read(fn), Path(fn).name)
            for x in opt.get('Manipulations') or []:
                if x not in opt_manips: opt_manips.append(x)
        base_name = (p.name or p.title()).strip() or f'Hairstyle {len(options) + 1}'; label_name = base_name; k = 2
        while label_name in used_names: label_name = f'{base_name} ({k})'; k += 1
        used_names.add(label_name); options.append(dict(Name=label_name, Description='', Priority=0, Files=opt_files, FileSwaps={}, Manipulations=opt_manips))
    if not options: raise ValueError(txt('No hairstyle was found in this file.'))
    pack_groups = [dict(Version=0, Name=txt('Hairstyle'), Description='', Type='Single', Priority=100, DefaultSettings=0, Options=options)]
    if viera:
        ear_holder = Pack(projects[0].pack_path, projects[0].pack.internal); ear_files = {k: keep_blob(ear_holder.read(ear_holder.names[mod.norm(v)]), Path(k).name) for k, v in mod.hide_viera_ears(ear_holder, sorted(viera)).items()}
        pack_groups.append(dict(Version=0, Name=txt('Ears removed'), Description='', Type='Multi', Priority=100, DefaultSettings=1, Options=[dict(Name=txt('Viera: Vanilla ears'), Description='', Priority=0, Files=ear_files, FileSwaps={}, Manipulations=[])]))
    say(txt('Writing the pack…')); dest.parent.mkdir(parents=True, exist_ok=True); fd, tmp = tempfile.mkstemp(dir=dest.parent, suffix='.partial'); os.close(fd)
    try:
        with ZipFile(tmp, 'w', ZIP_DEFLATED, compresslevel=2) as z:
            for n, b in packed.items(): z.writestr(n, b)
            js = lambda n, x: z.writestr(n, json.dumps(x, ensure_ascii=False, indent=2))
            js('meta.json', dict(FileVersion=3, Name=title or txt('Hairstyle collection'), Author=f'Hairportweave {config.VERSION}', Description=f'Hairportweave {config.VERSION}', Version='1.0.0', Website='', ModTags=[]))
            js('default_mod.json', dict(Name='', Priority=0, Files={}, FileSwaps={}, Manipulations=[]))
            for idx, g in enumerate(pack_groups, 1): js(f'group_{idx:03}_hairportweave.json', g)
        if os.name != 'nt': os.chmod(tmp, 0o644)
        try: os.link(tmp, dest)
        except FileExistsError: raise ValueError(txt('This file already exists. Choose another name: a pack is never replaced.')) from None
        except OSError:
            with open(dest, 'xb') as b, open(tmp, 'rb') as a: shutil.copyfileobj(a, b)
    finally: os.unlink(tmp)
    return dest, notes


def forget(file_path):
    """Take a project off the list. Its internal converted pack is deleted if no remaining project uses it."""
    f = Path(file_path)
    try: src = Path(json.loads(f.read_text(encoding='utf-8')).get('source', ''))
    except (OSError, ValueError): src = None
    d = f.parent / 'removed'; d.mkdir(exist_ok=True); t = d / f.name; n = 2
    while t.exists(): t = d / f'{f.stem} {n}.json'; n += 1
    f.rename(t)
    if src and config.CONVERTED.exists() and config.CONVERTED.resolve() in src.resolve().parents:
        still = set()
        for g in config.PROJECTS.glob('*.json'):
            try: still.add(Path(json.loads(g.read_text(encoding='utf-8')).get('source', '')).resolve())
            except (OSError, ValueError): pass
        if src.resolve() not in still: src.unlink(missing_ok=True)
    return t


def forget_packs(file_path, gone):
    f = Path(file_path); d = json.loads(f.read_text(encoding='utf-8')); gone = {str(g) for g in gone}; d['exports'] = [e for e in d.get('exports') or [] if e not in gone]; m = f.stat(); t = f.with_suffix('.tmp'); t.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8'); os.utime(t, (m.st_atime, m.st_mtime)); t.replace(f)       # same date: the list keeps its order
