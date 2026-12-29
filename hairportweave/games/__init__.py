"""The games from which hairstyles can be taken. One module per game: adding a game is adding a line here and its reader.

A reader has one function, convert(file, dest, say): it writes in dest a Penumbra pack with the hairstyle on a head of FFXIV. The rest of the program (preview, races, tools, export) only knows this pack."""
from dataclasses import dataclass
from importlib import import_module


@dataclass(frozen=True)
class Game:
    key: str; name: str; short: str; colours: tuple; files: tuple = (); ready: bool = False       # files: extensions to list
    def reader(self): return import_module(f'.{self.key}', __package__)
    def thumbnail(self, file): return self.reader().thumbnail(file)
    def convert(self, file, dest, say): return self.reader().convert(file, dest, say)


GAMES = (
    Game('sims4', 'The Sims 4', 'S4', ('#1f9e8f', '#7be0a4'), ('.package',), True),
    Game('cyberpunk2077', 'Cyberpunk 2077', '2077', ('#8a6d12', '#f2d64b')),
    Game('bg3', 'Baldur’s Gate 3', 'BG3', ('#571b2c', '#c9774f')),
)
def game(key): return next((g for g in GAMES if g.key == key), None)
