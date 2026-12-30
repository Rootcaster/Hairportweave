<p align="center"><img src="hairportweave/hairportweave.svg" width="96" alt=""></p>

# Hairportweave

[English](README.md) · [Français](README.fr.md) · **Deutsch**

[Website](https://rootcaster.github.io/Hairportweave/) · [Herunterladen](https://github.com/Rootcaster/Hairportweave/releases)

Hairportweave bringt **Frisuren aus anderen Spielen zu deinem Charakter in Final Fantasy XIV**. Es setzt die Frisur auf einen Kopf aus FFXIV, passt sie an jedes Volk an, Frauen und Männer, und erstellt ein Penumbra-Paket (`.pmp`). Du brauchst weder Blender noch 3D-Kenntnisse.

| Spiel | Dateien | Stand |
|---|---|---|
| Die Sims 4 | `.package` | Verfügbar |
| Cyberpunk 2077 | | In Entwicklung |
| Baldur’s Gate 3 | | In Entwicklung |

> [!WARNING]
> **Noch in Entwicklung, mit Fehlern.** Sieh dir das Ergebnis im Spiel an, bevor du es benutzt.
>
> Wenn eine Frisur falsch aussieht, [schick mir den Link zu ihrer Seite](https://github.com/Rootcaster/Hairportweave/issues/new?template=mod.yml), nicht die Datei.

## Was du brauchst

- Final Fantasy XIV und [Penumbra](https://github.com/xivdev/Penumbra).
- Eine **Frisur für Die Sims 4**: eine `.package`-Datei. Entpacke sie zuerst, wenn sie in einer `.zip` oder `.rar` steckt. Die Sims 4 muss nicht installiert sein.

Hairportweave enthält keine Frisur und keine Spieldatei.

## Installieren

Lade die neueste Version von der [Versionsseite](https://github.com/Rootcaster/Hairportweave/releases/latest) herunter:

| System | Datei |
|---|---|
| Windows | `Hairportweave.exe` |
| Linux | `Hairportweave-x86_64.AppImage` oder `Hairportweave.flatpak` |

Das Windows-Programm ist nicht signiert: SmartScreen zeigt eventuell eine Warnung.

## Eine Frisur umwandeln

1. **Erster Start.** Prüfe die zwei Ordner, die Hairportweave gefunden hat: deine Penumbra-Mods und das Spiel.
2. **Wähle das Spiel**, dann den Ordner mit deinen Dateien. Seine Unterordner werden auch durchsucht.
3. **Wähle die Frisur.** Gibt es zwei Versionen, nimm die in hoher Qualität.
4. **Hak die Völker an**, die sie bekommen sollen, unter der Vorschau. Klicke auf einen Namen, um das Ergebnis zu sehen.
5. **Bessere das Ergebnis nach** mit den Werkzeugen rechts: Ohren freilegen, von der Haut abheben, verschieben, glätten, Größe ändern, Strähnen radieren oder entfernen. Jedes Volk hat seine eigenen Korrekturen.
6. **Platziere die zweite Farbe**, die Strähnchenfarbe deines Charakters: in Strähnen, auf einer Hälfte oder von der Mitte abwärts. Mit einem Pinsel fügst du von Hand etwas hinzu, mit einem Radierer entfernst du es, und ein Farbeimer färbt eine ganze Strähne mit einem Klick. Schalte im Spiel die Strähnchen deines Charakters ein.
7. **Exportiere das Paket**, importiere es in Penumbra und wähle an deinem Charakter die Frisur, die es ersetzt.

Um mehrere Frisuren in ein Paket zu legen, öffne **Meine Projekte** und klicke auf **In einem Paket zusammenfassen…**: Ein Menü in Penumbra wählt danach zwischen ihnen.

Alles lässt sich rückgängig machen, und deine Projekte werden von selbst gespeichert.

## Grenzen

- Lange Haare schwingen mit den Knochen einer Frisur des Spiels, nicht mit einer eigenen Bewegung für jeden Schnitt. Kurze Schnitte folgen dem Kopf.
- Perlen und Haargummis nehmen die Haarfarbe an.
- Haare können durch Hüte ragen.
- Rasierte Seiten, die auf die Haut des Sims gemalt sind, werden nicht übernommen.
- Die Glanzlichter werden aus dem Licht des Originalbilds berechnet.
- „Ohren der Miqo’te entfernen“ ändert das Gesicht nicht: Bei einem Vanilla-Gesicht bleibt die Haut in den Ohren.

Die Originaldatei wird nie verändert und ein vorhandenes Paket nie überschrieben. Alles läuft auf deinem Computer. Keine deiner Dateien verlässt ihn. Einmal am Tag fragt Hairportweave bei GitHub nach einer neuen Version: Das kannst du in den Einstellungen abschalten. Das Flatpak hat keinen Internetzugang und fragt daher nie.

## Respektiere die Autoren

Eine Frisur gehört der Person, die sie gemacht hat. **Behalte das Paket für dich, außer der Autor erlaubt dir, sie umzuwandeln und zu teilen.** Verkaufe es nie.

## Aus dem Quellcode starten

Python 3.12 oder neuer:

```bash
pip install -r requirements.txt
python -m hairportweave
```

Was sich in jeder Version ändert: [CHANGELOG.md](CHANGELOG.md) (auf Englisch).

## Transparenz

Hairportweave entsteht durch Vibe Coding, mit Claude.

## Lizenz

[MIT](LICENSE), © 2026 RootCaster. Python, NumPy, PyOpenGL, Pillow und Qt for Python (LGPL) haben jeweils ihre eigene Lizenz.

Fanprojekt, nicht verbunden mit Square Enix, Electronic Arts, CD PROJEKT RED, Larian Studios, Penumbra oder den Autoren der Frisuren. Die Namen der Spiele gehören ihren Inhabern. FINAL FANTASY XIV © SQUARE ENIX.
