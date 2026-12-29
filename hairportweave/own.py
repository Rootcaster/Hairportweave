"""What is particular to this program: its colours, its measures and its sentences. The names below are read by the files shared with the other programs of the series."""
ZOOM = .12, 3.       # height of the picture, closest and farthest
VIEW = 0., 1., 1.       # 3D views: height of the centre, height of the picture, size of the original compared with the result
BRUSHES = 'smooth', 'erase', 'dye', 'undye'; BRUSH = 3.; TOOLS = {}; TIME = 1., 1.       # tools that follow the mouse
SHAPE_KEYS = True       # keep the spare vertices with which the game flattens the hair below a hat
PALETTE = ('#191b22', '#272a35', '#a1523f', '#a9afc4')       # window, fields, selection, outline of the boxes
BONES = 'c0201', 'c0201'
SAY = dict(       # sentences of the window that are not the same in every program
    setup='Bring hairstyles from other games to your FFXIV character. To do it, the program reads the files of the game and your Penumbra mod folder. Nothing leaves your computer.',
    mods_folder='<b>Your Penumbra mod folder</b> (it contains your mods and your bodies)',
    read_bodies='Save and continue',
    home='‹  Hairstyles',
    delete_pack='Delete the created pack…',
    delete_hint='Only the pack created by Hairportweave. The original file is never touched.',
    removed='The original file and the packs already created stay on your computer.',
    trash='They go to the trash. The original file, the project in this list and what is already installed in Penumbra are not touched.',
    textures='Textures', start='Starting point', advice='Tools',
    no_projects='Your projects will appear here after your first hairstyle.', resume='Resume a project', edit='{n} change', edits='{n} changes',
    created='<b>{pack}</b> is ready.<br><br>1. Import it into Penumbra.<br>2. Enable it and choose the hairstyle it replaces.<br><br>Ask its author before sharing it.',
)
