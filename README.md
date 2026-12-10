# ALComic

![Titelbild](docs/bilder/titelbild.jpg)

Eine Comic-App für Schulkinder – als Ersatz für «Comic Life». Entwickelt mit Claude am Schulhaus Altstetterstrasse, Zürich.
Aktuelle Version: **Alpha 0.6** (Änderungen: [CHANGELOG.md](CHANGELOG.md))

## Benutzen
1. [`dist/ALComic.html`](dist/ALComic.html) herunterladen.
2. Per Doppelklick in **Chrome oder Edge** öffnen. Es braucht keine Installation und kein Konto.
3. Comic anlegen (Einfach oder Profi) und die Schritte durchgehen: **Seiten → Drehbuch → Skizze → Sprechblasen → Zeichnen → Ausmalen → Fertig**.

Comics werden automatisch im Browser gespeichert. Am Ende der Lektion als Datei sichern: «Titel_JJJJ-MM-TT_HH-MM.alcomic» (z.B. in OneDrive). Ältere `.comic`-Dateien lassen sich ebenfalls öffnen.

| Start | Seiten |
|---|---|
| ![Start](docs/bilder/start.png) | ![Seiten](docs/bilder/seiten.png) |
| **Sprechblasen** | **Zeichnen mit Hilfe-Modus** |
| ![Sprechblasen](docs/bilder/sprechblasen.png) | ![Zeichnen](docs/bilder/zeichnen.png) |
| **Foto anpassen** | |
| ![Foto anpassen](docs/bilder/foto.png) | |

## Was die App kann
- **Zwei Modi:** *Einfach* (4 Schritte, grosse Knöpfe – auch für Jüngere) und *Profi* (7 Schritte, alle Werkzeuge). Jederzeit umschaltbar.
- **Seiten:** 20 Seitenaufteilungen (1–9 Bilder, Streifen, schräge Action-Layouts), Fenster teilen und Ecken verschieben, **«Selber aufteilen»** (Seite mit der Schere zerschneiden und als eigene Vorlage speichern), Fotos mit Comic-Filtern (Comic, Pop-Art, Raster, Retro …) und **«Foto anpassen»** (ganzes Foto sichtbar, Teil ausserhalb des Fensters blass, verschieben, skalieren, einrasten), Hintergründe (Action-Linien, Strahlen, Tempo-Linien, Raster, Verlauf).
- **Drehbuch:** Story-Plan (Wer? Wo? Problem? Ende?) und Zeilen pro Bild, per Ziehen oder «Alles verteilen» auf die Seite.
- **Sprechblasen:** Sprechen, Denken, Rufen, Flüstern, Eckig, Funk, Erzähler – Zeiger zur Figur, 6 Schriften, wachsen bei langem Text mit. Geräusche und Titel in 3D-Schrift mit **eigenem Wort**, gezeichnete Sticker im Comic- und Manga-Stil, eigene Bilder mit «Hintergrund entfernen».
- **Zeichnen:** Ebenen Skizze / Linien / Farbe, Bleistift, Filzstift, Tusche, Pinsel, Spray, Radierer, Farbeimer, «Im Bildfenster bleiben». Linie, Rechteck, Kreis und Pfeil bleiben bearbeitbare Objekte.
- **Gliederpuppe (Profi):** 3D-Zeichenpuppe in sechs Figuren (Holzpuppe, Comic-Held, Comic-Heldin, Manga, Chibi, Kind) mit zehn Posen. Gelenke drehen, von allen Seiten anschauen, aufs Blatt legen und darüber zeichnen. Liegt auf der Skizzen-Ebene und wird nicht mitgedruckt.
- **Auswählen:** Objekte anklicken und verschieben, vergrössern, drehen, ändern. Rahmen um Gezeichnetes ziehen, um es zu verschieben oder zu skalieren.
- **Fertig:** Lesemodus, Drucken, PNG-Export, Ausmal-Vorlagen (ohne Farbe, leere Blasen, leere Seite).
- **Rechtsklick-Menü** überall auf der Seite (Löschen, Kopieren, Einfügen, Foto entfernen …), Entf/Rücktaste zum Löschen
- **Hilfe-Modus** wie in den anderen AL-Apps, Rückgängig/Wiederholen, automatisches Speichern.

## Zwei Varianten, ein Programm
Der gemeinsame Code liegt in `src/app.html`. Die Varianten unterscheiden sich nur im Marken-Block (Name, Logo, Themes) – die AL-Version ist ein Skin.

| Variante | Marke | Status |
|---|---|---|
| ALComic (Schule Altstetterstrasse) | `brands/al.json` | aktiv |
| allgemeine Variante (ganze Schweiz, andere Schulen und Länder) | `brands/pausiert/ch.json` | pausiert bis zur Beta |

## Entwickeln
```
python3 build.py          # baut dist/<Variante>.html, prüft gleichen Code; Version aus CHANGELOG.md
python3 tests/smoke.py    # Funktionstest (headless Chrome, Playwright)
python3 tests/menu.py     # Rechtsklick-Menüs, Kopieren/Einfügen, Entf/Rücktaste
python3 tests/layout.py   # «Selber aufteilen»: schneiden, Vorlage speichern und wiederfinden
python3 tests/puppe.py    # Gliederpuppe: Pose, aufs Blatt legen, wieder bearbeiten, Druck
python3 tests/screens.py  # Bildschirmgrössen; mit --bilder neue Bildschirmfotos für docs/bilder
```
Mehr: [docs/code-aufbau.md](docs/code-aufbau.md) · Stand und offene Punkte: [docs/versionen.md](docs/versionen.md) · Veröffentlichen: [docs/veroeffentlichen.md](docs/veroeffentlichen.md)

## Online öffnen (GitHub Pages)
Sobald das Repository öffentlich und GitHub Pages eingeschaltet ist:

| Für wen | Adresse |
|---|---|
| Startseite (Lehrpersonen, Eltern) | https://schule-al.github.io/ALComic/ |
| Direkt zur App | https://schule-al.github.io/ALComic/dist/ALComic.html |

## Lizenz
**Frei nutzbar für Schulen:** [CC BY-NC 4.0](LICENSE). Name und Logo des Schulhauses Altstetterstrasse sind ausgenommen.
