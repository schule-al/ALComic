# ALComic – Arbeitsregeln für Claude

- **Keine Emojis** – weder in der App (Knöpfe, Meldungen, Texte) noch in Doku, Changelog, Commits oder Antworten –, ausser Nic erlaubt es ausdrücklich. Nachfragen ist erlaubt. Für Symbole in der App die schlichten Linien-Icons (`IC` / `icon()`) verwenden.
- Ausnahme, die Nic bestätigen muss: Die Sticker im Schritt «Sprechblasen» sind Inhalt für die Kinder (Emoji-Zeichen). Stand siehe `docs/versionen.md`.
- Schweizer Rechtschreibung (ss statt ß), Sprache Deutsch.
- Jede ausgelieferte Version: nächste Nummer (Alpha 0.x), kurzer Eintrag in `CHANGELOG.md` (Neu / Geändert / Behoben), dann `python3 build.py`, `python3 tests/smoke.py`, `python3 tests/screens.py`, danach auf GitHub hochladen.
- Gemeinsamer Code in `src/app.html`, Marken nur in `brands/` (AL ist ein Skin). Bis zur Beta nur die AL-Version bauen und testen (siehe `docs/versionen.md`).
