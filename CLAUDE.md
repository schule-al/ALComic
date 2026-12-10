# ALComic – Arbeitsregeln für Claude

- **Keine Emojis** – weder in der App (Knöpfe, Meldungen, Texte) noch in Doku, Changelog, Commits oder Antworten –, ausser Nic erlaubt es ausdrücklich.
  - Nachfragen ist erlaubt: «Darf ich hier Emojis verwenden?»
  - Erlaubt Nic es nicht oder sind Emojis nicht nötig: **eigene Icons generieren** (in der App die schlichten Linien-Icons `IC` / `icon()` bzw. eigene SVG-Zeichnungen).
  - Auch erlaubt: fragen «Soll ich Icons generieren?» und darauf hinweisen, dass eigene Icons mehr Ressourcen brauchen als Emojis. Aber Emojis nie einfach so verwenden.
- Sticker sind eigene SVG-Zeichnungen (`STICKER_SETS`, Comic- und Manga-Stil, Entscheid 29.11.2026). Neue Sticker im gleichen Stil zeichnen. `tests/smoke.py` prüft, dass die App keine Emojis enthält.
- Schweizer Rechtschreibung (ss statt ß), Sprache Deutsch.
- Jede ausgelieferte Version: nächste Nummer (Alpha 0.x), kurzer Eintrag in `CHANGELOG.md` (Neu / Geändert / Behoben), dann `python3 build.py`, `python3 tests/smoke.py`, `python3 tests/menu.py`, `python3 tests/layout.py`, `python3 tests/puppe.py`, `python3 tests/screens.py`, danach auf GitHub hochladen.
- Gemeinsamer Code in `src/app.html`, Marken nur in `brands/` (AL ist ein Skin). Bis zur Beta nur die AL-Version bauen und testen (siehe `docs/versionen.md`).
