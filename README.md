<p align="center"><img src="hairportweave/hairportweave.svg" width="96" alt=""></p>

# Hairportweave

**English** · [Français](README.fr.md) · [Deutsch](README.de.md)

[Website](https://rootcaster.github.io/Hairportweave/) · [Download](https://github.com/Rootcaster/Hairportweave/releases)

Hairportweave brings **hairstyles from other games to your Final Fantasy XIV character**. It places the hairstyle on a head of FFXIV, fits it to every race, women and men, and creates a Penumbra pack (`.pmp`). You do not need Blender or any 3D knowledge.

| Game | Files | State |
|---|---|---|
| The Sims 4 | `.package` | Available |
| Cyberpunk 2077 | | In development |
| Baldur’s Gate 3 | | In development |

> [!WARNING]
> **Still in development, with bugs.** Look at the result in the game before using it.
>
> If a hairstyle looks wrong, [send me the link to its page](https://github.com/Rootcaster/Hairportweave/issues/new?template=mod.yml), not the file.

## What you need

- Final Fantasy XIV and [Penumbra](https://github.com/xivdev/Penumbra).
- A **hairstyle for The Sims 4**: a `.package` file. Extract it first if it comes in a `.zip` or a `.rar`. You do not need to have The Sims 4 installed.

Hairportweave contains no hairstyle and no game file.

## Install

Download the latest version from the [releases page](https://github.com/Rootcaster/Hairportweave/releases/latest):

| System | File |
|---|---|
| Windows | `Hairportweave.exe` |
| Linux | `Hairportweave-x86_64.AppImage` or `Hairportweave.flatpak` |

The Windows program is not signed, so SmartScreen may warn you.

## Convert a hairstyle

1. **First start.** Check the two folders Hairportweave found: your Penumbra mods and the game.
2. **Choose the game**, then the folder that contains your files. Its subfolders are searched too.
3. **Choose the hairstyle.** If there are two versions, take the one in high quality.
4. **Check the races** that should get it, below the preview. Click a name to see it.
5. **Correct the result** with the tools on the right: clear the ears, lift off the skin, move, smooth, resize, erase or remove strands. Each race has its own corrections.
6. **Place the second colour**, the one of your character’s highlights: on the strands, on one half, or from the middle down. A brush adds some by hand, an eraser takes some off, and a paint bucket colours a whole strand in one click. In the game, switch on the highlights of your character.
7. **Export the pack**, import it into Penumbra, then choose the hairstyle it replaces on your character.

To put several hairstyles in one pack, open **My projects** and click **Combine into one pack…**: a menu in Penumbra then chooses between them.

You can undo everything, and your projects are saved by themselves.

## Limits

- Long hair swings with the bones of a hairstyle of the game, not with a movement made for each cut. Short cuts follow the head.
- Beads and hair ties take the colour of the hair.
- Hair can go through hats.
- Shaved sides painted on the skin of the Sim are not taken.
- The highlights are worked out from the light of the original picture.
- “Remove the ears of the Miqo’te” does not change the face: with a Vanilla face, the skin inside the ears stays.

The original file is never changed, and an existing pack is never overwritten. Everything runs on your computer. None of your files leave it. Once a day, Hairportweave asks GitHub whether there is a new version: you can turn this off in the settings. The Flatpak has no internet access, so it never asks.

## Respect the authors

A hairstyle belongs to the person who made it. **Keep the pack for yourself, unless its author allows you to convert and share it.** Never sell it.

## Run from source

Python 3.12 or newer:

```bash
pip install -r requirements.txt
python -m hairportweave
```

What changed in each version: [CHANGELOG.md](CHANGELOG.md).

## Transparency

Hairportweave is made by vibe coding, with Claude.

## Licence

[MIT](LICENSE), © 2026 RootCaster. Python, NumPy, PyOpenGL, Pillow and Qt for Python (LGPL) each have their own licence.

Fan project, not affiliated with Square Enix, Electronic Arts, CD PROJEKT RED, Larian Studios, Penumbra or the authors of the hairstyles. The names of the games belong to their owners. FINAL FANTASY XIV © SQUARE ENIX.
