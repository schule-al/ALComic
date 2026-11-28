# Veröffentlichen – Checkliste

Stand: 28.11.2026 (Alpha 0.2). Das Repository ist **privat**. Alles ist vorbereitet; veröffentlicht wird erst nach Entscheid.

## Warum es jetzt noch nicht online geht
Mit einem kostenlosen GitHub-Konto funktioniert GitHub Pages nur bei **öffentlichen** Repositories.

## Was schon bereit ist
- `index.html` – Startseite mit Logo, «App öffnen», «Herunterladen» und Bildern. Liest die Version automatisch aus `CHANGELOG.md`.
- `dist/ALComic.html` – die App selbst, direkt verlinkbar.
- `.nojekyll`, `docs/bilder/` (Bildschirmfotos 1366×768), `LICENSE` (CC BY-NC 4.0).
- Keine Namen von Kindern oder andere persönliche Daten im Code.

## Wenn wir veröffentlichen (ca. 5 Minuten)
1. GitHub → Repository → **Settings → General → Danger Zone → Change visibility → Make public**.
2. **Settings → Pages**: Source «Deploy from a branch», Branch `main`, Ordner `/ (root)`, *Save*.
3. 1–2 Minuten warten, dann https://mrprimeminister6.github.io/ALComic/ öffnen und testen.

## Gut zu wissen
- Sichtbar wird **alles** im Repository, auch alte Versionen und die Commit-Absender.
- Die App lädt Schriften von Google Fonts. Ohne Internet werden Ersatzschriften verwendet.
