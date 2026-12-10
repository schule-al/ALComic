# Code-Aufbau

Stand: Alpha 0.2 · Code in `src/app.html`, Marken in `brands/`, fertige Datei in `dist/ALComic.html`

## Prinzip: ein Programm, Marken als Skin
- **Ein gemeinsamer Code** (`src/app.html`): HTML, CSS und JavaScript. Keine Bibliotheken, keine Installation. Er enthält **keinen Markennamen und kein Logo**.
- **Marken-Dateien** (`brands/al.json`, pausiert: `brands/pausiert/ch.json`): `id`, `name`, `file`, `themes`, `logo` (SVG mit Platzhalter `{ID}` für eindeutige IDs).
- **Build** (`build.py`): setzt pro aktiver Marke nur den Block zwischen `<!-- BRAND:START -->` und `<!-- BRAND:END -->` ein (`window.BRAND={…}`), trägt Version und «Was ist neu?» aus `CHANGELOG.md` ein (`window.APP`) und schreibt `dist/<Datei>`. Prüft, dass kein Markenname im gemeinsamen Code steht und dass alle Varianten ausserhalb des Marken-Blocks identisch sind. Marken in `brands/pausiert/` werden nicht gebaut.
- Zur Laufzeit liest der Code `window.BRAND`: Fenstertitel, Name (`[data-brand-name]`, Startseite), Logo (Kopfzeile, Startseite, Favicon).
- `src/app.html` läuft auch ungebaut (Name «Comic», Version «dev»).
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
| Gliederpuppe | `DOLL_BODIES` (Masse in Kopfhöhen), `DOLL_POSES`, Gelenkkette `dollJoints`, Winkel pro Gelenk in Grad (`R = Ry·Rx·Rz`). Eigene 3D-Darstellung ohne Bibliothek: Kugeln und Kapseln, Parallelprojektion, von hinten nach vorne gezeichnet (`dollRender`, `dollSVG`). Editor `openDollEditor` (Ziehen dreht um die Blickachse, `deRotate`). Auf der Seite Element `type:"doll"` mit `doll:{body,pose,yaw,pitch,look}`, gezeichnet in `.dolls` unter den Zeichen-Ebenen; im Druck nur mit «Skizze mitdrucken» |
| Eigene Aufteilungen | Werkzeug «Selber aufteilen» (`openLayoutEditor`, `leCut` mit `clipHalf`). Vorlagen `{id:'my…',name,polys}` in `localStorage` (`alcomic.layouts`) und in `comic.layouts`; `getLayout` sucht in beiden, `syncComicLayouts` übernimmt Vorlagen aus geöffneten Dateien |
| Sprechblasen-Formen | `shapeParts`: Ellipse, Wolke, Zacken, Funk, Eckig, Kasten + Zeiger |
| Elemente | `newElement`, Ziehen/Grösse/Drehen/Zeiger in `elDown`; Typen: Blasen, `sfx`, `sticker`, `image`, `shape` |
| Zeichnen | `startDraw`/`addPt`/`endStroke`, Farbeimer `bucketFill`, Formen → `makeShape` |
| Foto anpassen | `enterCrop`/`exitCrop`, Ebene `#crop` über der Seite (ganzes Foto blass mit Maske, Ecken, Einrasten), Ansicht zoomt mit `cropView` |
| Rechtsklick-Menü | `ctxMenu` (Menü), Kontext über `elementAt`/`panelAt`, Kopieren/Einfügen `copyEl`/`pasteEl` |
| Sticker | `STICKER_SETS` (Comic/Manga, SVG 100×100), `stickerSVG` (Anzeige), `stickerURL` (Export als Bild); alte Emoji-Sticker (`text`) werden weiter angezeigt |
| Auswählen | `selDown`, `liftFloat`, `commitFloat` (Bereich aus der Ebene heben und wieder absetzen) |
| Rückgängig | Zustands-Schnappschüsse der Seite + Bildausschnitte der Ebenen |
| Export | `renderPageCanvas` zeichnet die ganze Seite neu (Druck, PNG, Vorschau, Lesemodus) |
| Speichern | IndexedDB `comic-planer` (automatisch) und `.alcomic` (JSON mit eingebetteten Bildern) |
| Hilfe-Modus | Liste `HELP` (Selektor, Titel, Erklärung); im Hilfe-Modus werden Klicks abgefangen, ausser Navigation |

## Datenformat `.alcomic`
JSON: `{id, title, mode, format, pages:[{layout, gutter, margin, borderW, bg, panels:[{pts, fill, pat, img}], elements:[…], layers:{sketch, ink, color (PNG-dataURL)}, script:[…]}], plan, layerVis, layerOp}`.
