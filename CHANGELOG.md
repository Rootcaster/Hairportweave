# Changelog

Notable changes of each published version, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the numbers follow [Semantic Versioning](https://semver.org/): new features raise the middle number, fixes raise the last one.

Patch notes in English, French and German: [releases](https://github.com/Rootcaster/Hairportweave/releases).

## [Unreleased]

## [0.5.1] - 2026-12-30

### Fixed

- On Linux, the window stayed black under Wayland with an NVIDIA graphics card: the program now asks for desktop OpenGL, not OpenGL ES.
- On Linux, when the graphics driver refuses OpenGL 3.3, the program tries OpenGL 3.0, X11, then software drawing. If nothing works, a message says so.

## [0.5.0] - 2026-12-30

### Added

- Long hair from The Sims 4 now swings, with the moving bones of a hairstyle of the game. Convert the hairstyle again to get it.

### Fixed

- A hairstyle that brings its own moving bones keeps its movement when it is given to another race or moved to another number. It used to become rigid.

## [0.4.0] - 2026-12-30

### Added

- “Colour eraser”, beside the colour brush: rub the hair to take the second colour off. It works on what you point at, even on the large triangles of the hairstyles of the game. It replaces the box “Take the second colour off” of the brush. Projects already saved do not change.
- “Paint bucket”: click a strand to give it the second colour whole, or to take it off. On the hairstyles of the game, whose strands are sewn together, a click often colours a larger part. The pointer becomes a bucket: the tip of the paint shows where you click.

### Fixed

- Models that hold two different addresses for their data are read like in the game, and no longer stop the program with an error (“index … is out of bounds”).
- A very dense hairstyle takes less memory, with the same result.

## [0.3.0] - 2026-12-29

### Added

- “Combine into one pack…”: several hairstyles in one Penumbra mod, with a menu to choose between them.
- Preview colour: five colours for the hair and the highlights. The pack does not change.
- “Duplicate”, for a project.

### Fixed

- The brushes (smooth, erase, colour) follow the mouse on the hair again instead of turning the view.
- Some hairstyles lost their textures when moved to another number.
- Removing a project also deletes the converted file that only it used.
- Changing the language saves the open project first, then opens it again.

## [0.2.1] - 2026-12-29

### Fixed

- “Remove the ears of the Miqo’te” no longer replaces faces: it brought the Vanilla face back over one from another mod. Only the hairstyle changes now.
- The picture of the hairstyle replaced follows the race shown.

## [0.2.0] - 2026-12-29

### Added

- Second colour (the highlights of the character): on the strands, on the left or right half, from the middle down, or nowhere, with an “Invert” box. A colour brush spreads it or takes it off by hand.
- The ears of the Miqo’te and of the Viera can be removed, for characters who wear ears from another mod. They are options of the pack in Penumbra.
- “Replaces” shows the hairstyles of the game with their pictures. Only those that every checked race has are listed.

### Changed

- “Taken from” and “Placed first on” are gone from the left column: they had no use here.

### Fixed

- Miqo’te characters could appear bald in game. The ears of the game now have a material of their own in the pack, and the models follow the hairstyles of the game more closely. Packs made with 0.1.0 have to be exported again.

## [0.1.0] - 2026-12-29

### Added

- First version: hairstyles of The Sims 4 (`.package`) turned into Penumbra packs, for every race, women and men.
- List of the hairstyles of a folder and of its subfolders, with the picture of their author.
- Strands placed on the head of FFXIV, with relief, opacity and highlights made from the original picture. The colour is the one of the character.
- Tools to correct the hairstyle of each race, length setting, choice of the hairstyle replaced, 3D preview.
- Cyberpunk 2077 and Baldur’s Gate 3 announced in the menu, not available yet.

[Unreleased]: https://github.com/Rootcaster/Hairportweave/compare/v0.5.1...HEAD
[0.5.1]: https://github.com/Rootcaster/Hairportweave/releases/tag/v0.5.1
[0.5.0]: https://github.com/Rootcaster/Hairportweave/releases/tag/v0.5.0
[0.4.0]: https://github.com/Rootcaster/Hairportweave/releases/tag/v0.4.0
[0.3.0]: https://github.com/Rootcaster/Hairportweave/releases/tag/v0.3.0
[0.2.1]: https://github.com/Rootcaster/Hairportweave/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/Rootcaster/Hairportweave/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Rootcaster/Hairportweave/releases/tag/v0.1.0
