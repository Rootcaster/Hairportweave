<p align="center"><img src="hairportweave/hairportweave.svg" width="96" alt=""></p>

# Hairportweave

[English](README.md) · **Français** · [Deutsch](README.de.md)

[Site](https://rootcaster.github.io/Hairportweave/) · [Télécharger](https://github.com/Rootcaster/Hairportweave/releases)

Hairportweave apporte **les coiffures d’autres jeux à ton personnage de Final Fantasy XIV**. Il pose la coiffure sur une tête de FFXIV, l’ajuste à toutes les races, femmes et hommes, et crée un pack Penumbra (`.pmp`). Pas besoin de Blender ni de connaissances en 3D.

| Jeu | Fichiers | État |
|---|---|---|
| Les Sims 4 | `.package` | Disponible |
| Cyberpunk 2077 | | En cours de développement |
| Baldur’s Gate 3 | | En cours de développement |

> [!WARNING]
> **Encore en développement, avec des bugs.** Regarde le résultat dans le jeu avant de l’utiliser.
>
> Si une coiffure s’affiche mal, [envoie-moi le lien de sa page](https://github.com/Rootcaster/Hairportweave/issues/new?template=mod.yml), pas le fichier.

## Ce qu’il te faut

- Final Fantasy XIV et [Penumbra](https://github.com/xivdev/Penumbra).
- Une **coiffure pour Les Sims 4** : un fichier `.package`. Décompresse-le d’abord s’il arrive dans un `.zip` ou un `.rar`. Tu n’as pas besoin d’avoir Les Sims 4 installé.

Hairportweave ne contient aucune coiffure et aucun fichier de jeu.

## Installer

Télécharge la dernière version sur la [page des versions](https://github.com/Rootcaster/Hairportweave/releases/latest) :

| Système | Fichier |
|---|---|
| Windows | `Hairportweave.exe` |
| Linux | `Hairportweave-x86_64.AppImage` ou `Hairportweave.flatpak` |

Le programme Windows n’est pas signé : SmartScreen peut afficher un avertissement.

## Convertir une coiffure

1. **Premier lancement.** Vérifie les deux dossiers trouvés par Hairportweave : tes mods Penumbra et le jeu.
2. **Choisis le jeu**, puis le dossier qui contient tes fichiers. Ses sous-dossiers sont lus aussi.
3. **Choisis la coiffure.** S’il y a deux versions, prends celle en haute qualité.
4. **Coche les races** qui doivent l’avoir, sous l’aperçu. Clique sur un nom pour la voir.
5. **Corrige le résultat** avec les outils de droite : dégager les oreilles, décoller de la peau, déplacer, lisser, changer la taille, gommer ou enlever des mèches. Chaque race a ses propres retouches.
6. **Place la seconde couleur**, celle des mèches de ton personnage : par mèches, sur une moitié ou du milieu aux pointes. Un pinceau en ajoute à la main, une gomme en enlève, et un pot de peinture colore une mèche entière en un clic. Dans le jeu, active les mèches de ton personnage.
7. **Exporte le pack**, importe-le dans Penumbra, puis choisis sur ton personnage la coiffure qu’il remplace.

Pour réunir plusieurs coiffures dans un seul pack, ouvre **Mes projets** et clique sur **Regrouper en un seul pack…** : un menu dans Penumbra permet ensuite de choisir.

Tu peux tout annuler, et tes projets s’enregistrent tout seuls.

## Limites

- Les cheveux longs se balancent avec les os d’une coiffure du jeu, pas avec un mouvement propre à chaque coupe. Les coupes courtes suivent la tête.
- Les perles et les élastiques prennent la couleur des cheveux.
- Les cheveux peuvent traverser les chapeaux.
- Les côtés rasés peints sur la peau du Sim ne sont pas repris.
- Les reflets sont déduits de la lumière de l’image d’origine.
- « Enlever les oreilles des Miqo’tes » ne modifie pas le visage : avec un visage Vanilla, la peau à l’intérieur des oreilles reste.

Le fichier d’origine n’est jamais modifié, et un pack existant n’est jamais écrasé. Tout se passe sur ton ordinateur. Aucun de tes fichiers n’en sort. Une fois par jour, Hairportweave demande à GitHub s’il existe une nouvelle version : tu peux le désactiver dans les réglages. Le Flatpak n’a pas accès à internet, il ne le demande donc jamais.

## Respecter les auteurs

Une coiffure appartient à la personne qui l’a faite. **Garde le pack pour toi, sauf si son auteur t’autorise à la convertir et à la partager.** Ne le vends jamais.

## Lancer depuis le code source

Python 3.12 ou plus récent :

```bash
pip install -r requirements.txt
python -m hairportweave
```

Ce qui change à chaque version : [CHANGELOG.md](CHANGELOG.md) (en anglais).

## Transparence

Hairportweave est fait en vibe coding, avec Claude.

## Licence

[MIT](LICENSE), © 2026 RootCaster. Python, NumPy, PyOpenGL, Pillow et Qt for Python (LGPL) ont chacun leur licence.

Projet de fan, sans lien avec Square Enix, Electronic Arts, CD PROJEKT RED, Larian Studios, Penumbra ou les auteurs des coiffures. Les noms des jeux appartiennent à leurs propriétaires. FINAL FANTASY XIV © SQUARE ENIX.
