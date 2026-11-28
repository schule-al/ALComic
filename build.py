"""Baut die fertige App aus EINEM gemeinsamen Code – wie beim AL-Podcast-Studio.

src/app.html            gemeinsamer Programmcode (für alle Varianten gleich)
brands/*.json           aktive Marken: Name, Logo, Themes, Dateiname
brands/pausiert/*.json  Marken, die bis zur Beta NICHT gebaut werden
CHANGELOG.md            oberste Version kommt in die App («Was ist neu?»)
dist/                   fertige Dateien

Pro Variante wird nur der Block zwischen <!-- BRAND:START --> und <!-- BRAND:END -->
ausgetauscht. Alles andere ist Byte für Byte identisch (wird unten geprüft).
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).parent
src = (ROOT / 'src' / 'app.html').read_text()
log = (ROOT / 'CHANGELOG.md').read_text()

# Schutz: im gemeinsamen Code darf kein Markenname fest stehen
common = re.sub(r'<!-- BRAND:START.*?<!-- BRAND:END -->', '', src, flags=re.S)
for word in ['ALComic', 'Altstetterstrasse', 'Comic-Studio']:
    assert word not in common, f'«{word}» steht fest im gemeinsamen Code – gehört in brands/*.json'

# Version und «Was ist neu?» aus dem Changelog
changes = []
for block in re.split(r'^## ', log, flags=re.M)[1:]:
    head, *lines = block.strip().split('\n')
    changes.append({'v': head.strip(), 'items': [l[2:].strip() for l in lines if l.startswith('- ')]})
assert changes, 'CHANGELOG.md enthält keine Version («## Alpha …»)'
version = changes[0]['v']
vblock = ('<!-- VERSION:START --><script>window.APP=' +
          json.dumps({'version': version, 'changes': changes[:6]}, ensure_ascii=False).replace('</', '<\\/') +
          ';</script><!-- VERSION:END -->')
src = re.sub(r'<!-- VERSION:START -->.*?<!-- VERSION:END -->', lambda m: vblock, src, flags=re.S)

m = re.search(r'(<!-- BRAND:START[^>]*-->)(.*?)(<!-- BRAND:END -->)', src, re.S)
assert m, 'Marken-Block fehlt in src/app.html'
out = []
for f in sorted((ROOT / 'brands').glob('*.json')):          # nur aktive Marken, nicht brands/pausiert/
    b = json.loads(f.read_text())
    block = '<script>window.BRAND=' + json.dumps({k: b[k] for k in ('id', 'name', 'themes', 'logo')}, ensure_ascii=False).replace('</', '<\\/') + ';</script>'
    html = src[:m.start(2)] + block + src[m.end(2):]
    html = html.replace('<title>Comic</title>', f'<title>{b["name"]}</title>', 1)
    (ROOT / 'dist').mkdir(exist_ok=True)
    (ROOT / 'dist' / b['file']).write_text(html)
    out.append(b['file'])

def strip(h):
    h = re.sub(r'<!-- BRAND:START.*?<!-- BRAND:END -->', '', h, flags=re.S)
    return re.sub(r'<title>.*?</title>', '', h, count=1)
files = [(ROOT / 'dist' / n).read_text() for n in out]
assert all(strip(x) == strip(files[0]) for x in files), 'Varianten weichen ausserhalb des Marken-Blocks ab!'
for n in out:
    print(f'{n:24s} {len((ROOT / "dist" / n).read_text())/1e3:5.0f} kB  ·  Version {version}')
print('OK: Gemeinsamer Code ist in allen Varianten identisch.')
