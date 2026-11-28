"""Baut die fertige App aus dem Quellcode.

src/app.html     Programmcode (HTML, CSS, JavaScript in einer Datei)
CHANGELOG.md     Versionen – die oberste Version wird in die App eingetragen,
                 die Einträge erscheinen in der App unter «Was ist neu?»
dist/ALComic.html  fertige Datei zum Weitergeben

Nur der Block zwischen <!-- VERSION:START --> und <!-- VERSION:END --> wird ersetzt.
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).parent
src = (ROOT / 'src' / 'app.html').read_text()
log = (ROOT / 'CHANGELOG.md').read_text()

changes = []
for block in re.split(r'^## ', log, flags=re.M)[1:]:
    head, *lines = block.strip().split('\n')
    items = [l[2:].strip() for l in lines if l.startswith('- ')]
    changes.append({'v': head.strip(), 'items': items})
assert changes, 'CHANGELOG.md enthält keine Version («## Alpha …»)'
version = changes[0]['v']

m = re.search(r'<!-- VERSION:START -->.*?<!-- VERSION:END -->', src, re.S)
assert m, 'VERSION-Block fehlt in src/app.html'
block = ('<!-- VERSION:START --><script>window.APP=' +
         json.dumps({'version': version, 'changes': changes[:6]}, ensure_ascii=False).replace('</', '<\\/') +
         ';</script><!-- VERSION:END -->')
html = src[:m.start()] + block + src[m.end():]
out = ROOT / 'dist' / 'ALComic.html'
out.parent.mkdir(exist_ok=True)
out.write_text(html)
print(f'{out.name}  {len(html)/1e3:.0f} kB  ·  Version {version}')
