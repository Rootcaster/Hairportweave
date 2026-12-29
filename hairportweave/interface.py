"""Hairportweave window: what is particular to this program. The library comes from from_mod.py, the rest from window.py."""
from .window import *
from .from_mod import *
import os, uuid
from PySide6.QtCore import QPointF, QSize
from PySide6.QtGui import QFont, QIcon, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QDialog, QListWidget, QListWidgetItem
from . import cuts, dye, games, hair, preview, races, skin
from .project import Project
from .workshop import Choices, Workshop, key_of


STEPS = 'Game', 'Hairstyle', 'Conversion', 'Adjustments'
def steps(now):
    """Where the user is, in one line."""
    l = QHBoxLayout(); l.setSpacing(10)
    for k, n in enumerate(STEPS):
        if k: l.addWidget(label('›', 'step', False))
        l.addWidget(label(f'{k + 1}  {txt(n)}', 'step_now' if k == now else 'step', False))
    l.addStretch(1); return l


def cut_icon(race, n):
    """Picture of a hairstyle of the game, as in its character creation."""
    a = cuts.picture(race, n); return QIcon(QPixmap.fromImage(QImage(a.tobytes(), a.shape[1], a.shape[0], 4 * a.shape[1], QImage.Format_RGBA8888))) if a is not None else QIcon()


class Banner(QWidget):
    """Top of the card of a game: its colours and its short name. No picture of the game."""
    def __init__(self, game): super().__init__(); self.game = game; self.setFixedHeight(190); self.setAttribute(Qt.WA_TransparentForMouseEvents)
    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); w, h = self.width(), self.height(); clip = QPainterPath(); clip.addRoundedRect(0, 0, w, h + 20, 15, 15); p.setClipPath(clip); g = QLinearGradient(0, 0, w, h); on = self.game.ready
        for k, c in enumerate(self.game.colours): c = QColor(c); g.setColorAt(k, c if on else QColor.fromHsvF(max(c.hueF(), 0), c.saturationF() * .45, c.valueF() * .5))
        p.fillRect(self.rect(), g); p.setPen(QPen(QColor(255, 255, 255, 38 if on else 16), 13, Qt.SolidLine, Qt.RoundCap))
        for k in range(-2, 9): x = k * w / 7; q = QPainterPath(QPointF(x, -20)); q.cubicTo(x + 70, h * .35, x - 60, h * .6, x + 40, h + 20); p.drawPath(q)
        f = QFont(self.font()); f.setPixelSize(56); f.setBold(True); p.setFont(f); p.setPen(QColor(255, 255, 255, 245 if on else 120)); p.drawText(self.rect(), Qt.AlignCenter, self.game.short)


class MainWindow(Workshop, FromMod, Window):
    shape_shown = None       # what the right view was made from
    item = None       # hairstyle that is worked on
    target = None       # shown on the right view
    wanted = None       # preview asked for while another one was being prepared
    filling = False
    game = None       # chosen on the first page
    pictures = {}       # those of the hairstyles already seen
    todo = ()
    palette_key = 'chestnut'

    # ----- home: games, hairstyles of a game, projects
    def _build_home(self, w):
        self.library = QStackedWidget(); self.library.addWidget(self._games_page()); self.recent = QVBoxLayout(); self.t_rec = label('', 'q'); self.b_combine = make_button('Combine into one pack…', self.combine_projects, help_text='Put several converted hairstyles into one Penumbra mod, with a menu to switch between them.'); g = QScrollArea(); g.setWidgetResizable(True); g.setWidget(page(self.recent)); self.library.addWidget(page(column(row(label('Saved projects', 't'), None, self.b_combine), self.t_rec, g, margin=20))); self.library.addWidget(self._cuts_page())
        icon = QLabel(); icon.setPixmap(QIcon(str(Path(__file__).with_name(f'{NAME.lower()}.svg'))).pixmap(42, 42)); self.sections = QButtonGroup(self); nav = []
        for i, name in enumerate(('Games', 'My projects')): b = make_button(name, lambda i=i: self.library.setCurrentIndex(i)); b.setObjectName('nav'); b.setCheckable(True); self.sections.addButton(b, i); nav.append(b)
        nav[0].setChecked(True); motto = label(txt(phrase()), 'phrase'); motto.setMinimumHeight(2 * motto.fontMetrics().lineSpacing()); motto.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        rail = page(column(row(icon, label(NAME, 'brand', False), None), motto, *nav, None, make_button('Settings', lambda: self.go_to(self.p_setup)), row(make_button('Help', self.help_text), make_button('About', self.about)), self.language_menu(), label(version_text(), 's', False), margin=20, gap=14)); rail.setObjectName('rail'); rail.setFixedWidth(284)
        l = QHBoxLayout(w); l.setContentsMargins(18, 18, 18, 18); l.setSpacing(16); l.addWidget(rail); l.addWidget(self.library, 1)
    def _games_page(self):
        self.cards = {}; cards = QHBoxLayout(); cards.setSpacing(18)
        for g in games.GAMES:
            b = QPushButton(); b.setObjectName('game'); b.setAccessibleName(g.name + (' · ' + txt('In development') if not g.ready else '')); b.setEnabled(g.ready); b.setMinimumSize(210, 330); b.setMaximumHeight(380); b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding); b.setCursor(Qt.PointingHandCursor if g.ready else Qt.ArrowCursor); b.clicked.connect(lambda _, g=g: self.choose_game(g))
            text = page(column(label(g.name, 'game_name'), label('Choose a hairstyle  →' if g.ready else 'It will arrive in a later version.', 's'), None, row(label('Available' if g.ready else 'In development', 'ready' if g.ready else 'soon', False), None), margin=18, gap=8)); l = column(Banner(g), text, gap=0); l.setStretch(1, 1); b.setLayout(l); [x.setAttribute(Qt.WA_TransparentForMouseEvents) for x in b.findChildren(QWidget)]; self.cards[g.key] = b; cards.addWidget(b)
        w = page(column(steps(0), label('Which game does the hairstyle come from?', 't'), label('Other games will be added over time.', 's'), cards, None, margin=28, gap=16)); w.setObjectName('card'); return w
    def _cuts_page(self):
        self.t_game = label('', 't'); self.folder = label('', 's'); self.filter = QLineEdit(); self.filter.setPlaceholderText(txt('Search a hairstyle…')); self.filter.setClearButtonEnabled(True); self.filter.textChanged.connect(self.filter_files); self.filter.returnPressed.connect(self.open_selected); self.order = QComboBox(); self.order.addItems([txt('Newest first'), txt('Name')]); self.order.activated.connect(lambda _: self.list_files())
        self.files = QListWidget(); self.files.setObjectName('cuts'); self.files.setViewMode(QListWidget.IconMode); self.files.setResizeMode(QListWidget.Adjust); self.files.setMovement(QListWidget.Static); self.files.setIconSize(QSize(170, 170)); self.files.setGridSize(QSize(204, 232)); self.files.setWordWrap(True); self.files.setSpacing(4); self.files.itemActivated.connect(lambda _: self.open_selected()); self.files.currentRowChanged.connect(lambda i: self.open_item.setEnabled(i >= 0))
        self.counter = label('', 's', False); self.open_item = make_button('Convert this hairstyle  →', self.open_selected, True); self.open_item.setMinimumHeight(42); self.b_folder = make_button('Change folder', self.choose_folder)
        w = page(column(row(make_button('‹  Games', lambda: self.library.setCurrentIndex(0)), steps(1)), self.t_game, self.folder, row(self.filter, self.order, self.b_folder), self.files, row(self.counter, None, self.open_item), margin=28, gap=14)); w.layout().setStretch(4, 1); w.setObjectName('card'); return w
    def fill_home(self):
        fs = list(config.PROJECTS.glob('*.json')) if config.PROJECTS.exists() else []
        if hasattr(self, 'b_combine'): self.b_combine.setVisible(len(fs) >= 2)
    def combine_projects(self):
        """Build one Penumbra pack with a Single choice menu from several saved projects."""
        fs = sorted(config.PROJECTS.glob('*.json'), key=lambda f: -f.stat().st_mtime) if config.PROJECTS.exists() else []; entries = []
        for f in fs:
            try: d = json.loads(f.read_text(encoding='utf-8'))
            except (OSError, ValueError): continue
            if Path(d.get('source', '')).exists(): entries.append((f, d))
        if len(entries) < 2: return self.show_error(txt('Choose at least two projects to combine.'))
        first_plan = entries[0][1]['edits'][-1]['plan'] if entries[0][1].get('edits') else {}
        first_num = next((v.get('number') for k, v in first_plan.items() if k.startswith('hair:') and v.get('number')), None) or 115
        D = QDialog(self); D.setWindowTitle(txt('Combine into one pack')); D.setMinimumWidth(520)
        e_title = QLineEdit(txt('Hairstyle collection')); c_num = QComboBox(); c_num.setMaxVisibleItems(20)
        for n in cuts.numbers(['0201', '0101']): c_num.addItem(cut_icon('0201', n), txt('Hairstyle {n}', n=n), n)
        c_num.setCurrentIndex(max(c_num.findData(first_num), 0))
        boxes = {}; box_list = QVBoxLayout(); box_list.setSpacing(6)
        for f, d in entries: b = QCheckBox((d.get('name') or d['title']).replace('&', '&&')); b.setChecked(True); boxes[f] = b; box_list.addWidget(b)
        box_list.addStretch(1); s = QScrollArea(); s.setWidgetResizable(True); s.setMinimumHeight(180); s.setWidget(page(box_list))
        go = make_button('Create pack…', D.accept, True)
        for b in boxes.values(): b.toggled.connect(lambda _: go.setEnabled(sum(x.isChecked() for x in boxes.values()) >= 2))
        D.setLayout(column(label('All chosen hairstyles replace the same hairstyle number in game: switch between them in Penumbra’s dropdown menu.', 's'), self._line('Pack name', e_title), self._line('Replaces', c_num), label('Projects included', 'eyebrow'), s, row(None, make_button('Cancel', D.reject), go), margin=18, gap=12)); self.dialog = D
        if D.exec() != QDialog.Accepted: return
        chosen = [f for f, b in boxes.items() if b.isChecked()]; title = e_title.text().strip() or txt('Hairstyle collection'); num = c_num.currentData()
        name = re.sub(r'[^\w +-]+', ' ', title).strip() or 'Hairstyles'; start_dir = Path(config.read_data().get('outputs') or Path.home()) / f'{name}.pmp'
        dest, _ = QFileDialog.getSaveFileName(self, txt('Export PMP'), str(start_dir), txt('Penumbra pack (*.pmp)'))
        if not dest: return
        if not dest.lower().endswith('.pmp'): dest += '.pmp'
        if Path(dest).exists(): return self.show_error(txt('This file already exists. Choose another name: a pack is never replaced.'))
        config.remember(outputs=str(Path(dest).parent))
        def completed(res):
            r, notes = res; b = QMessageBox(QMessageBox.Information, txt('Pack created'), txt(own.SAY['created'], pack=escape(Path(r).name)), parent=self)
            b.setInformativeText('\n\n'.join(dict.fromkeys(notes))); d = b.addButton(txt('Open the folder'), QMessageBox.ActionRole); b.addButton(txt('Close'), QMessageBox.AcceptRole); self.dialog = b; b.exec(); b.clickedButton() is d and QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(r).parent)))
        self.run_job(lambda d: project.export_combined(chosen, num, title, dest, d), completed, 'Creating the pack', can_cancel=True)
    def choose_game(self, g): self.game = g; self.t_game.setText(txt('{game}: choose a hairstyle', game=g.name)); self.filter.clear(); self.library.setCurrentIndex(2); self.list_files()
    def list_files(self):
        """Files of the folder and of those inside it. The pictures come after, without blocking the window."""
        self.files.clear(); root = Path(config.read_data().get('folder_' + self.game.key) or Path.home()); self.folder.setText(str(root)); usual = QIcon(self._framed(QIcon(str(Path(__file__).with_name(f'{NAME.lower()}.svg'))).pixmap(84, 84))); found = []
        for d, inside, l in os.walk(root):
            depth = len(Path(d).relative_to(root).parts); inside[:] = [x for x in inside if not x.startswith('.')] if depth < (1 if root == Path.home() else 6) else []       # the whole home folder is never searched
            for n in l:
                if n.lower().endswith(self.game.files):
                    try: found.append((Path(n).stem, str(Path(d) / n), os.stat(Path(d) / n).st_mtime))
                    except OSError: pass
            if len(found) > 2000: break
        for name, f, _ in sorted(found, key=(lambda x: -x[2], lambda x: x[0].casefold())[self.order.currentIndex()]): i = QListWidgetItem(self.pictures.get(f, usual), name.replace('_', ' ')); i.setData(Qt.UserRole, f); i.setToolTip(f); i.setTextAlignment(Qt.AlignHCenter); self.files.addItem(i)
        self.filter_files(self.filter.text()); self.draw_pictures()
    def _framed(self, p, side=170):
        """The same size for every picture, so that the names stay in line."""
        r = QPixmap(side, side); r.fill(Qt.transparent); q = QPainter(r); q.setRenderHint(QPainter.SmoothPixmapTransform); p = p.scaled(side, side, Qt.KeepAspectRatio, Qt.SmoothTransformation) if max(p.width(), p.height()) > 100 else p; q.drawPixmap((side - p.width()) // 2, (side - p.height()) // 2, p); q.end(); return r
    def draw_pictures(self):
        """A few at a time, only for the hairstyles that have not been drawn."""
        self.todo = [self.files.item(i).data(Qt.UserRole) for i in range(self.files.count()) if self.files.item(i).data(Qt.UserRole) not in self.pictures]; self.todo and QTimer.singleShot(0, self._draw_some)
    def _draw_some(self):
        end = time.monotonic() + .03
        while self.todo and time.monotonic() < end:
            f = self.todo.pop(0); p = QPixmap()
            try: raw = self.game.thumbnail(f)
            except Exception: raw = None       # an unreadable file is announced when it is opened
            if raw and p.loadFromData(raw):
                self.pictures[f] = QIcon(self._framed(p))
                for i in range(self.files.count()):
                    if self.files.item(i).data(Qt.UserRole) == f: self.files.item(i).setIcon(self.pictures[f])
        if self.todo: QTimer.singleShot(5, self._draw_some)
    def filter_files(self, text):
        found = [i for i in range(self.files.count()) if text.casefold() in self.files.item(i).text().casefold()]; [self.files.item(i).setHidden(i not in found) for i in range(self.files.count())]; self.files.setCurrentRow(found[0] if found else -1); self.open_item.setEnabled(bool(found))
        self.counter.setText(txt('Hairstyles found: {n}', n=len(found)) if found else txt('No hairstyle in this folder. Files expected: {kinds}', kinds=', '.join(self.game.files)))
    def choose_folder(self):
        f = QFileDialog.getExistingDirectory(self, txt('Folder of your hairstyles'), self.folder.text())
        if f and self.keep_settings(**{'folder_' + self.game.key: f}): self.list_files()
    def open_selected(self):
        i = self.files.currentItem()
        if i and not i.isHidden() and not self.busy: self.load_mod(i.data(Qt.UserRole))
    def convert_now(self, f, say):
        """The hairstyle on a head of FFXIV, as a pack kept with the projects: the original file is no longer needed after that."""
        config.CONVERTED.mkdir(parents=True, exist_ok=True); dest = config.CONVERTED / f'{uuid.uuid4().hex}.pmp'
        try: return self.game.convert(Path(f), dest, say)
        except BaseException: dest.unlink(missing_ok=True); raise
    def load_mod(self, f, member=None):
        if self.busy: return
        name = Path(f).stem.replace('_', ' ')
        self.run_job(lambda d: Project(self.convert_now(f, d), title=name), self.show_outfit, 'Converting the hairstyle')
    def open_file(self, f):
        g = next((g for g in games.GAMES if g.ready and f.suffix.lower() in g.files), None)
        if g: self.choose_game(g); self.load_mod(str(f))
        else: Window.open_file(self, f)
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls() and self.pages.currentWidget() is self.p_home: e.acceptProposedAction()
    def dropEvent(self, e):
        f = next((Path(u.toLocalFile()) for u in e.mimeData().urls() if any(g.ready and u.toLocalFile().lower().endswith(g.files) for g in games.GAMES)), None)
        QTimer.singleShot(0, lambda: self.open_file(f) if f else self.show_error(txt('This file does not come from a game that {name} knows.', name=NAME)))
    def run_setup(self):
        m, j = self.e_mods.text().strip(), self.e_game.text().strip()
        try: bodies.run_setup(m, j)
        except ValueError as e: return self.show_error(str(e))
        if self.keep_settings(mods=m, game_dir=j): self.show_home()
    def _build_choices(self, w): pass       # the hairstyle opens at once: nothing to choose before

    # ----- page of the mod
    def _build_outfit(self, w):
        self.sizes = []; self.cam = renderer.Camera((0, 0, 0), 1.); self.v1 = self.v2 = self.viewer('', self.cam); self.v2.moved.connect(self.v2.update)       # a single view: the shared code knows it under both names
        self.l_info = label('', 'ok'); self.l_info.hide(); self.toolbar = QProgressBar(); self.toolbar.setRange(0, 0); self.toolbar.setFixedHeight(6); self.toolbar.setTextVisible(False); quiet = self.toolbar.sizePolicy(); quiet.setRetainSizeWhenHidden(True); self.toolbar.setSizePolicy(quiet); self.toolbar.hide()
        self.contents = QListWidget(); self.contents.currentRowChanged.connect(self.choose_item)
        self.options = page(column(label('Hairstyle', 'q'), self.contents, margin=14)); self.options.setObjectName('card'); self.options.setMinimumWidth(270); self.options.setMaximumWidth(360)
        self.c_version = QComboBox(); self.c_version.setAccessibleName(txt('Version shown')); self.c_version.setMaxVisibleItems(24); self.c_version.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed); self.c_version.activated.connect(lambda _: self.show_target()); self.l_version = label('Version shown', folded=False)
        views = [make_button(n, lambda a=a: self.turn(a)) for n, a in (('Front', 0), ('Back', 180), ('Side', 90), ('Other side', -90))]; canvas = self.v2
        self.l_palette = label('Preview colour', folded=False); self.c_palette = QComboBox(); [self.c_palette.addItem(txt(n), k) for k, n, *_ in preview.PALETTES]; self.c_palette.setAccessibleName(txt('Preview colour')); self.c_palette.activated.connect(lambda _: self.choose_palette(self.c_palette.currentData()))
        line = row(self.l_version, self.c_version); line.setStretch(1, 1); self.l_view = label('', 's'); stage = page(column(row(*views, None, self.l_palette, self.c_palette), canvas, self.toolbar, line, self.l_view, gap=10)); stage.layout().setStretch(1, 1)
        self.t_targets = label('', 'q'); self.choices = Choices(); self.choices.changed.connect(self.checked); self.choices.pointed.connect(self.pointed); self.l_count = label('', 's', False); wide = QScrollArea(); wide.setWidgetResizable(True); wide.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded); wide.setWidget(self.choices); wide.setMinimumHeight(172); wide.setMaximumHeight(190)
        self.below = page(column(row(self.t_targets, label('Check what you want. Click a name to see it.', 's', False), None, self.l_count, make_button('Check all', lambda: self.check_all(True)), make_button('Uncheck all', lambda: self.check_all(False))), wide, margin=12)); self.below.setObjectName('card'); self.settings = QVBoxLayout(); self.settings.setSpacing(6); self.options.layout().insertLayout(2, self.settings); self._build_tools()
        self.b_undo, self.b_redo = make_button('Undo', self.undo), make_button('Redo', self.redo); self.project_name = label('', 'eyebrow', False); self.project_name.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred); self.b_export = make_button(txt('Export PMP'), self.export_pack, True)
        self.footer = page(row(make_button(own.SAY['home'], self.leave), self.b_undo, self.b_redo, self.project_name, make_button('Help', self.help_text), self.b_export)); self.footer.layout().setStretch(3, 1); self.footer.layout().setContentsMargins(0, 0, 0, 0)
        self.timeline = QListWidget()
        self.timeline.setAccessibleName(txt('History'))
        self.timeline.setMaximumHeight(158)
        self.timeline.itemClicked.connect(self.restore_step)
        self.options.layout().addWidget(label('History', 'q'))
        self.options.layout().addWidget(self.timeline)
        split = QSplitter(Qt.Horizontal); split.setChildrenCollapsible(False); [split.addWidget(x) for x in (self.options, stage, self.bench)]; split.setStretchFactor(1, 1); split.setSizes([290, 680, 360])
        self.l_unsaved = label('', 'warn'); self.unsaved_bar = page(row(self.l_unsaved, make_button('Save again', self.save_project))); self.unsaved_bar.layout().setStretch(0, 1); self.unsaved_bar.layout().setContentsMargins(0, 0, 0, 0); self.unsaved_bar.hide()
        w.setLayout(column(steps(3), self.footer, self.unsaved_bar, split, self.below, self.l_info, margin=14, gap=10)); w.layout().setStretch(3, 1)
    # no animation, no tool: what the shared window does with them is empty
    def to_rest(self): pass
    def forget_moves(self): pass
    def follow_skin(self): pass
    def set_busy(self, v): self.busy = v; self.timeline.setEnabled(not v); self.toolbar.setVisible(v); self.footer.setEnabled(not v)
    def say(self, t): self.l_info.setText(t); self.l_info.setVisible(bool(t))
    def turn(self, a): self.cam.yaw, self.cam.pitch, self.cam.cam_height = a, 0., 1.; self.cam.centre = np.zeros(3); self.cam.whole = .8; self.v2.update()

    def show_outfit(self, p, message=None):
        self.displayed_steps = None
        title = p.name or p.pack.title
        self.p = p; self.item = self.target = self.wanted = self.tool = self.trial = self.spot = self.shape_shown = None; self.shown = {}; self.shapes = {}; self.setWindowTitle(NAME + ' · ' + p.pack.title); self.project_name.setText(self.fontMetrics().elidedText(title, Qt.ElideRight, 330)); self.project_name.setToolTip(title); self.v2.display([], []); self.turn(0); self.go_to(self.p_outfit)
        self.contents.blockSignals(True); self.contents.clear(); [self.contents.addItem(i.title()) for i in p.items]; self.contents.setCurrentRow(0); self.contents.blockSignals(False); notes = []
        if p.missing: notes.append(txt('This mod also has a tattoo for a body that is not in your Penumbra folder: {bodies}.', bodies=', '.join(p.missing)))
        if p.pack.found['paint']: notes.append(txt('Its face paints already work for every race: they are kept as they are.'))
        self.say('\n'.join(notes)); self.choose_item(0); self.save_project()
    def choose_item(self, n):
        if self.p and 0 <= n < len(self.p.items): self.item = self.p.items[n]; self.tool = self.trial = self.spot = None; self.target = next(iter(self.item.every()), None) if self.item.kind == 'hair' else None; self.fill(); self.show_target()

    # ----- targets and settings
    def fill(self):
        """Lists and settings of the item, as the plan says."""
        p, i = self.p, self.item; o = p.of(i); chosen = set(o['to']); self.filling = True; at = self.target; self.t_targets.setText(txt('Create this hairstyle for') if i.kind == 'hair' else txt('Give this makeup to') if i.kind == 'makeup' else txt('Give this tattoo to')); self.choices.fill(i.targets, chosen, at)
        self.fill_settings(o); self.filling = False; self.count(); self.show_tools()
    def count(self):
        self.update_history()
        n = len(self.p.of(self.item)['to']); self.l_count.setText(txt('{n} chosen', n=n)); self.b_undo.setEnabled(self.p.pos > 0); self.b_redo.setEnabled(self.p.pos < len(self.p.edits)); self.b_export.setEnabled(bool(self.p.changes()))
        for k, i in enumerate(self.p.items): m = len(self.p.of(i)['to']); self.contents.item(k).setText((txt('Hairstyle {n}', n=self.p.of(i)['number'] or i.number) if i.kind == 'hair' else i.title()) + (f'   ·   {m}' if m else ''))
    def record(self, what, **new): self.p.record(what, self.item, **new); self.displayed_steps = None; self.count(); self.save_project()
    def checked(self):
        """After a box was clicked: a group changes several lines, recorded once."""
        if self.filling or not self.p or not self.item: return
        to = self.choices.chosen(); before = self.p.of(self.item)['to']
        if to != before:
            self.record('Choice', to=to); new = [t for t in to if t not in before]
            if new and (len(new) == 1 or self.target not in to): self.choices.point(new[0])
            elif not self.tool: self.show_tools()
    def check_all(self, on): self.choices.check(list(self.choices.boxes), on)
    def point(self, t): self.choices.point(t)
    def pointed(self, t):
        if t != self.target: self.target = t; self.tool = self.trial = self.spot = None; self.show_tools(); self.show_target(); self.filling = True; self.fill_settings(self.p.of(self.item)); self.filling = False       # the picture of the hairstyle replaced follows the race

    def fill_settings(self, o):
        empty(self.settings); i = self.item; line = lambda t, x: self.settings.addLayout(self._line(t, x))
        if i.kind == 'hair':
            n = o['number'] or i.number; race = self.target or next(iter(o['to']), i.sources[0]); b = make_button(txt('Hairstyle {n}', n=n), self.choose_cut, help_text='Choose the hairstyle of FFXIV that gives way to the new one.'); b.setObjectName('cut'); b.setIcon(cut_icon(race, n)); b.setIconSize(QSize(56, 56)); b.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed); line('Replaces', b); self._slider('Length', 'length', o['length'], 50, 150)
            c = QComboBox(); c.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed); [c.addItem(txt(t), k) for k, t in dye.MODES]; c.setCurrentIndex(max(c.findData(o['colour']), 0)); c.setToolTip(txt('In the game, this is the colour of the highlights of your character. They must be switched on.')); c.activated.connect(lambda _, c=c: self.change('Second colour', colour=c.currentData())); line('Second colour', c)
            for name, key, what in (('Invert', 'swap', 'The second colour goes where it was not.'), ('Remove the ears of the Miqo’te', 'bare_cats', 'For those who wear ears from another mod. The face is not changed: with a Vanilla face, the skin inside the ears stays.'), ('Remove the ears of the Viera', 'bare_viera', 'For those who wear ears from another mod. They stay hidden with every hairstyle as long as the pack is switched on.')):
                b = QCheckBox(txt(name)); b.setToolTip(txt(what)); b.setChecked(o[key]); b.toggled.connect(lambda v, k=key, t=name: self.change(t, **{k: v})); self.settings.addWidget(b)
        else:
            self._slider('Strength', 'strength', o['strength'], 10, 100); b = QCheckBox(txt('All the skin of the mod')); b.setToolTip(txt('Otherwise only what is drawn on the skin is taken.')); b.setChecked(o['whole']); b.toggled.connect(lambda v: self.change('Skin', whole=v)); self.settings.addWidget(b)
        if i.two_sides(self.p.pack):
            c = QComboBox(); c.addItem(txt('Left'), 1); c.addItem(txt('Right'), -1); c.setCurrentIndex(c.findData(o['side'])); c.setToolTip(txt('The Vanilla skin is the same on both sides: a tattoo made for one side appears on both.') if i.kind == 'tattoo' else txt('The faces of the game are the same on both sides: this makeup, different on each side, keeps only one.')); c.activated.connect(lambda _, c=c: self.change('Side', side=c.currentData())); line('Side kept (Vanilla)' if i.kind == 'tattoo' else 'Side kept', c)
    def _line(self, t, x): l = label(t, folded=True); l.setMinimumWidth(80); r = row(l, x); r.setStretch(1, 1); return r
    def _slider(self, title, key, value, low, high):
        s = QSlider(Qt.Horizontal); s.setRange(low, high); s.setValue(round(value * 100)); s.setAccessibleName(txt(title)); n = label(f'{round(value * 100)} %', folded=False); n.setMinimumWidth(48); s.valueChanged.connect(lambda v: n.setText(f'{v} %')); wait = QTimer(s); wait.setSingleShot(True); wait.setInterval(350); s.valueChanged.connect(lambda _: wait.start()); wait.timeout.connect(lambda: self.change(title, **{key: s.value() / 100})); r = self._line(title, s); r.addWidget(n); self.settings.addLayout(r)
    def choose_cut(self):
        """Every hairstyle of the game that the checked races have, with its picture."""
        i = self.item; o = self.p.of(i); who = o['to'] or i.sources; race = self.target if self.target in who else who[0]; now = o['number'] or i.number; taken = {self.p.of(x).get('number') or x.number for x in self.p.items if x is not i and x.kind == 'hair'}
        D = QDialog(self); D.setWindowTitle(txt('Hairstyle replaced')); D.resize(760, 640); l = QListWidget(); l.setViewMode(QListWidget.IconMode); l.setIconSize(QSize(84, 84)); l.setGridSize(QSize(108, 122)); l.setResizeMode(QListWidget.Adjust); l.setMovement(QListWidget.Static); l.setUniformItemSizes(True)
        for n in cuts.numbers(who):
            if n in taken: continue
            x = QListWidgetItem(cut_icon(race, n), str(n)); x.setData(Qt.UserRole, n); x.setTextAlignment(Qt.AlignHCenter); l.addItem(x); n == now and l.setCurrentItem(x)
        go = make_button('Choose', D.accept, True); go.setEnabled(l.currentItem() is not None); l.currentItemChanged.connect(lambda *_: go.setEnabled(l.currentItem() is not None)); l.itemDoubleClicked.connect(lambda _: D.accept()); D.setLayout(column(label('Your character must wear the hairstyle you choose here. Only those that every checked race has are shown.', 's'), l, row(None, make_button('Cancel', D.reject), go), margin=14)); D.layout().setStretch(1, 1); self.cut_list = l
        if D.exec() == QDialog.Accepted and l.currentItem(): n = l.currentItem().data(Qt.UserRole); self.change('Replaces', number=None if n == i.number else n)
    def change(self, what, **new):
        o = self.p.of(self.item)
        if any(o[k] != v for k, v in new.items()):
            self.record(what, **new)
            if what == 'Replaces': QTimer.singleShot(0, self.refill)       # its picture
            self.show_target()
    def refill(self):
        if self.p and self.item: self.fill()

    # ----- previews
    def choose_palette(self, key):
        if key != self.palette_key: self.palette_key = key; self.show_target()
    def show_target(self):
        """Prepare both views in the background. A new request replaces the one that waits."""
        if not self.p or not self.item: return
        p, i, t = self.p, self.item, self.target; a = p.source(i, t) if t else p.of(i)['from'] or i.sources[0]; a = tuple(a) if isinstance(a, list) else a; l = p.versions(i, a); at = self.c_version.currentIndex() if getattr(self, 'version_of', None) == (id(p), i.key) else 0; at = at if 0 <= at < len(l) else 0; self.version_of = id(p), i.key
        [x.setVisible(i.kind == 'hair') for x in (self.l_palette, self.c_palette)]
        self.c_version.clear(); [self.c_version.addItem(n) for n, _ in l]; self.c_version.setCurrentIndex(at); [x.setVisible(len(l) > 1) for x in (self.c_version, self.l_version)]; self.v2.heading = i.name(t) if t else txt('Click a name below')
        if not l: return
        o = p.of(i); ask = i, a, t, l[at][1], json.dumps({**{k: v for k, v in o.items() if k not in ('to', 'from', 'number', 'edits')}, **({'palette': self.palette_key} if i.kind == 'hair' else {})}), json.dumps([*self.fixes(), *([self.trial] if self.trial else [])] if t else [])
        if self.busy: self.wanted = ask; return
        self.prepare(ask)
    def prepare(self, ask):
        p = self.p; i, a, t, file, settings, ops = ask; self.wanted = None; keys = (t and (i.key, a, t, file, settings, ops),)
        if all(not k or k in self.shown and k[:5] in self.shapes for k in keys): self._display(keys); self._said(i); return       # already known: at once
        def work(d):
            parsed = json.loads(settings); pal = parsed.get('palette', 'chestnut'); o = {k: v for k, v in parsed.items() if k != 'palette'}; r = {}; shapes = {}
            for k in keys:
                if not k or k in self.shown and k[:5] in self.shapes: continue
                b = k[2]; o_ = o; s = self.shapes.get(k[:5])
                if s is None: s = preview.Hairstyle(p.pack, i.number, file, a, b, o_.get('length'), o_.get('no_ears', True), o_['colour'], o_['swap'], not o_['bare_cats'], pal) if i.kind == 'hair' else preview.Face(p.pack, file, a, b, o_.get('whole', False), o_.get('strength', 1.), o['side']) if i.kind == 'makeup' else preview.Tattoo(p.pack, file, a, b, project.bodies(), **o_)
                r[k] = s.items(json.loads(k[5])), getattr(s, 'state', None); shapes[k[:5]] = s
            return r, shapes
        self.l_view.setText(txt('Preparing the preview. The first time with a body, it takes about fifteen seconds.') if i.kind == 'tattoo' else txt('Preparing the preview…'))
        def after(): self.wanted and self.p is p and self.prepare(self.wanted)
        def completed(r):
            if p is not self.p: return
            r, shapes = r; self.shown.update(r); self.shapes.update(shapes)
            while len(self.shapes) > 6: self.shapes.pop(next(iter(self.shapes)))
            while len(self.shown) > 24: self.shown.pop(next(iter(self.shown)))
            if not self.wanted: self._display(keys)
            self._said(i); after()
        def failed(m, d): self.v2.display([], []); self.l_view.setText(''); self.wanted = None; self.show_error(txt('This preview could not be made.') + '\n\n' + m, d)
        self.run_job(work, completed, failed=failed)
    def _said(self, i):
        bare = i.kind == 'hair' and self.p and self.p.of(i)['bare_cats'] and self.target in hair.CATS
        self.l_view.setText(dict(hair=txt('The head shown is Vanilla: the skin inside its ears belongs to the face, and the pack leaves faces alone.') if bare else txt('The two colours of the hair are examples. The ears of the Viera and the horns are not shown.'), makeup=txt('The skin colour of your character is not shown.'), tattoo=txt('Shown on a dummy: the skin itself stays plain.'))[i.kind])
    def _display(self, keys):
        k, = keys; x = self.shown[k][0] if k in self.shown else []; self.v2.display(x, [q.name for q in x])
        s = self.shape_shown = self.shapes.get(k[:5]) if k else None
        if s is not None and k in self.shown: s.state = self.shown[k][1]       # what the mouse starts from
        self.v2.point = None if self.spot is None or not self.target else self._seen(self.spot)
    def undo(self): self._step(self.p and self.p.undo)
    def redo(self): self._step(self.p and self.p.redo)
    def _step(self, f):
        if not self.p or self.pages.currentWidget() is not self.p_outfit or not f(): return
        op = self.p.edits[self.p.pos if f == self.p.undo else self.p.pos - 1]
        self.say(txt('Undone: {change}', change=tools.describe(op)) if f == self.p.undo else txt('Restored: {change}', change=tools.describe(op)))
        self.show_history_state()

    def update_history(self):
        p = self.p
        names = {part.key: part.title() for part in p.items}
        self.timeline.setEnabled(not self.busy)
        state = id(p), p.pos, len(p.edits), id(p.edits), tuple(names.items())
        if getattr(self, 'displayed_steps', None) == state:
            return
        self.displayed_steps = state
        self.timeline.clear()
        self.timeline.addItem(txt('Starting point'))
        for index, op in enumerate(p.edits, 1):
            title = tools.describe(op)
            item_name = names.get(op['item'])
            if item_name:
                title += ' · ' + item_name
            item = QListWidgetItem(f'{index}. {title}', self.timeline)
            item.setToolTip(title)
            if index > p.pos:
                item.setForeground(self.palette().color(QPalette.Disabled, QPalette.Text))
        self.timeline.setCurrentRow(p.pos)
        self.b_undo.setToolTip(self.timeline.item(p.pos).text() if p.pos else '')
        following = self.timeline.item(p.pos + 1)
        self.b_redo.setToolTip(following.text() if following else '')

    def restore_step(self, item):
        if self.busy or not self.p: return
        target = self.timeline.row(item)
        self.seek_history(target)

    def seek_history(self, target):
        if self.busy or target < 0 or target == self.p.pos:
            self.timeline.setCurrentRow(self.p.pos)
            return
        step = self.p.undo if target < self.p.pos else self.p.redo
        while self.p.pos != target and step():
            pass
        self.show_history_state()

    def show_history_state(self):
        e = self.p.edits[min(self.p.pos, len(self.p.edits) - 1)]; k = next((k for k, i in enumerate(self.p.items) if i.key == e['item']), 0)
        self.wait.stop()
        self.trial = None
        if self.p.items[k] is not self.item:
            self.contents.setCurrentRow(k)
            self.save_project()
            return
        self.fill()
        self.show_target()
        self.save_project()
    def leave(self):
        if not self.save_or_leave(True): return
        self.wanted = None; self.sections.button(0).setChecked(True); self.library.setCurrentIndex(2 if self.game else 0); self.game and self.list_files(); self.show_home()

    # ----- pack
    def usual_folder(self): return Path.home()
    def write_data(self, f):
        config.remember(outputs=str(Path(f).parent)); p = self.p
        def completed(r):
            saved = self.save_project(quiet=True); self.go_to(self.p_outfit); b = QMessageBox(QMessageBox.Information, txt('Pack created'), txt(own.SAY['created'], pack=escape(Path(r).name)), parent=self); more = list(dict.fromkeys(p.notes))
            if not saved: more.append(txt('The pack is complete, but your project could not be saved.') + ' ' + self.unsaved)
            b.setInformativeText('\n\n'.join(more)); d = b.addButton(txt('Open the folder'), QMessageBox.ActionRole); b.addButton(txt('Close'), QMessageBox.AcceptRole); self.dialog = b; b.exec(); b.clickedButton() is d and QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(r).parent)))
        self.run_job(lambda d: p.export_pack(f, d), completed, 'Creating the pack', can_cancel=True)


def main(file_path=None, lang=None): return run(MainWindow, file_path, lang)
