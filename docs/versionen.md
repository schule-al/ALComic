# ALComic: Versionen und Entwicklungsstand

Stand: 28.11.2026 · aktuelle Version: **Alpha 0.8**

## Herkunft
Ersatz für die App «Comic Life» (plasq), die an der Schule nicht mehr verfügbar ist. Erste Version am 28.11.2026 als «Comic-Planer», gleichentags umbenannt in **ALComic** (Schreibweise: grosses A, grosses L, dann «Comic»).

Aus Comic Life übernommen: Vorlagen/Seitenaufteilungen, Sprechblasen-Arten mit Zeiger, Erzähler-Kästen, 3D-Lettering für Geräusche und Titel, Script-Editor (→ Drehbuch mit Ziehen auf die Seite), Fotos in Bildfenstern mit Filtern, «Instant Alpha» (→ Hintergrund entfernen), Speedlines/Raster/Verläufe, Stile auf alle übertragen, Drucken.

## Zwei Varianten – ein Programm
Es gibt **einen gemeinsamen Programmcode**. Die AL-Version ist nur ein **Skin**: Name, Logo und (später) Farb-Themes. Alles andere läuft in beiden Varianten genau gleich und ist Byte für Byte identisch (wird beim Bauen automatisch geprüft). Details: `docs/code-aufbau.md`.

**Bis zur Beta pausiert (Entscheid 28.11.2026):** Während der Alpha wird nur die AL-Version gebaut, getestet und ausgeliefert. Die allgemeine Variante (`brands/pausiert/ch.json`) für die ganze Schweiz, andere Schulprojekte und andere Länder wird erst ab der Beta wieder gebaut und getestet. Bis dahin wird **nicht** zwischen den Varianten hin und her geprüft. Am 28.11.2026 einmal kontrolliert: baut und startet fehlerfrei.

| | ALComic (Schulhaus Altstetterstrasse) | allgemeine Variante – pausiert |
|---|---|---|
| Datei | ALComic.html | Comic-Studio.html (provisorisch) |
| Name | ALComic | «Comic-Studio» (provisorisch, beim Beta-Start festlegen) |
| Logo | Schulhaus in der Sprechblase (blau/schwarz/weiss) | gelber Kreis, weisse Sprechblase mit drei Punkten (provisorisch) |
| Themes | Standard (weitere Schulhaus-Themes möglich) | Standard |

Comic-Dateien (.alcomic) lassen sich in beiden Varianten öffnen.

## GitHub
- Repository: `schule-al/ALComic` (privat), seit Alpha 0.2 mit Code, fertiger Datei, Changelog und Doku.
- Jede neue Version wird dort hochgeladen (Code in `src/`, fertige Datei in `dist/`, Changelog, diese Übersicht).
- Startseite für GitHub Pages ist bereit (`index.html`). Online erst, wenn das Repository öffentlich ist. Schritte: `docs/veroeffentlichen.md`.

## Zielgeräte
- Laptops/Tablets mit HD-Auflösung (1280×720, 1366×768) und 1024×768, Windows, Chrome und Edge. Jedes Kind hat ein eigenes Gerät.
- Wird bei jeder Version automatisch geprüft für 1920×1080, 1366×768, 1280×720, 1280×800, 1024×768 (keine seitliche Scrollleiste, Kopfzeile einzeilig, Seite und Hilfe-Knopf sichtbar).
- Speichern: automatisch im Browser (IndexedDB) und als Datei `.alcomic` (JSON) für OneDrive.

## Gestaltung
- Gleiche Design-Sprache wie AL-Podcast-Studio: heller Cremeton, dunkle Kopfzeile, weisse Karten, nummerierte farbige Schritte, gelber Hauptknopf, «? Hilfe» unten rechts.
- Die App selbst ist schlicht; bunt sind die Inhalte, die die Kinder gestalten.
- Schriften Fredoka (Oberfläche) sowie Comic Neue, Andika, Patrick Hand, Bangers, Permanent Marker, Luckiest Guy (Comic) von Google Fonts. Ohne Internet: Ersatzschriften.

## Beim Beta-Start (Checkliste)
- **Mit Nic besprechen**, ob und wie die App veröffentlicht wird.
- Name und Logo der allgemeinen Variante festlegen.
- `brands/pausiert/ch.json` nach `brands/` verschieben, bauen, testen und ebenfalls auf GitHub hochladen. Ab dann werden beide Varianten bei jeder Version gebaut und getestet.
- Themes festlegen (z.B. Standard, Schulhaus-Farben, Hoher Kontrast).

## Arbeitsweise
- **Keine Emojis** in App, Doku und Antworten, ausser Nic erlaubt es ausdrücklich (Entscheid 28.11.2026). Nachfragen ist erlaubt; sonst eigene Icons generieren (Hinweis an Nic erlaubt, dass das mehr Ressourcen braucht). Sticker: seit Alpha 0.6 eigene Zeichnungen im Comic- und Manga-Stil (Entscheid 29.11.2026). Der Funktionstest prüft, dass die App-Datei keine Emojis enthält.
- Arbeitsregeln für Claude stehen zusätzlich in `CLAUDE.md`.
- Jede ausgelieferte Version bekommt die nächste Nummer (Alpha 0.3, 0.4 …) und einen kurzen Changelog-Eintrag (Neu / Geändert / Behoben) – im Changelog, in der App («Was ist neu?») und auf GitHub. Changelog insgesamt höchstens etwa 100 Zeilen.
- Vor dem Hochladen: `python3 build.py`, `python3 tests/smoke.py`, `python3 tests/menu.py`, `python3 tests/layout.py`, `python3 tests/puppe.py`, `python3 tests/screens.py`.
- Während der Alpha: nur die AL-Version bauen und testen. Ab Beta beide Varianten.
- Im gemeinsamen Code keine Markennamen oder Logos fest einbauen (das Build-Skript prüft das). Die AL-Version unterscheidet sich nur durch Name, Logo und Themes.
- Ab und zu bei Nic nachfragen: Wurde ALComic schon im Unterricht gebraucht? Was fehlt?

## Offene Punkte / Ideen
- Test im Unterricht (Einfach-Modus mit jüngeren Kindern, Profi-Modus mit 5./6. Klasse).
- Test auf iPad/Safari und Chromebook (Zeichnen mit Finger/Stift).
- Tutorials (kurze Videos) wie im Podcast-Studio.
- Masterseite (wiederkehrende Elemente auf allen Seiten), Verbindungs-Blasen, Seiten als PDF speichern.
- Schriften einbetten, falls die Schule keine Google Fonts erlaubt.
