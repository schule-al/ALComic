# Code-Aufbau

Stand: Alpha 0.2 · Code in `src/app.html`, fertige Datei in `dist/ALComic.html`

## Prinzip
- **Eine Datei** (`src/app.html`): HTML, CSS und JavaScript. Keine Bibliotheken, keine Installation.
- **Build** (`build.py`): ersetzt nur den Block zwischen `<!-- VERSION:START -->` und `<!-- VERSION:END -->` durch `window.APP={version, changes}` (aus `CHANGELOG.md`) und schreibt `dist/ALComic.html`. `src/app.html` läuft auch ungebaut (Version «dev»).
- **Tests** (`tests/`): headless Chrome mit Playwright.

## Aufbau der Seite (Ebenen von unten nach oben)
1. `.under` (SVG): Papier, Bildfenster, Fotos (mit Filter), Muster
2. Zeichen-Ebenen (Canvas, doppelte Auflösung): **Farbe**, **Linien**, **Skizze** + eine Strich-Ebene für den laufenden Strich
3. `.over` (SVG): Rahmen der Bildfenster, Auswahl, Bild-Nummern
4. `.elements` (HTML/SVG): Sprechblasen, Geräusche, Sticker, Bilder, Formen
5. `.floats`: ausgewählter Zeichnungs-Bereich (Werkzeug «Auswählen»)

## Wichtige Teile im Skript
| Bereich | Inhalt |
|---|---|
| Layouts | Seitenaufteilungen als Anteile; `computePanels` rechnet Rand und Abstand ein (auch schräge Fenster) |
| Sprechblasen-Formen | `shapeParts`: Ellipse, Wolke, Zacken, Funk, Eckig, Kasten + Zeiger |
| Elemente | `newElement`, Ziehen/Grösse/Drehen/Zeiger in `elDown`; Typen: Blasen, `sfx`, `sticker`, `image`, `shape` |
| Zeichnen | `startDraw`/`addPt`/`endStroke`, Farbeimer `bucketFill`, Formen → `makeShape` |
| Auswählen | `selDown`, `liftFloat`, `commitFloat` (Bereich aus der Ebene heben und wieder absetzen) |
| Rückgängig | Zustands-Schnappschüsse der Seite + Bildausschnitte der Ebenen |
| Export | `renderPageCanvas` zeichnet die ganze Seite neu (Druck, PNG, Vorschau, Lesemodus) |
| Speichern | IndexedDB `comic-planer` (automatisch) und `.alcomic` (JSON mit eingebetteten Bildern) |
| Hilfe-Modus | Liste `HELP` (Selektor, Titel, Erklärung); im Hilfe-Modus werden Klicks abgefangen, ausser Navigation |

## Datenformat `.alcomic`
JSON: `{id, title, mode, format, pages:[{layout, gutter, margin, borderW, bg, panels:[{pts, fill, pat, img}], elements:[…], layers:{sketch, ink, color (PNG-dataURL)}, script:[…]}], plan, layerVis, layerOp}`.
