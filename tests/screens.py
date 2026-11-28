"""Bildschirmgrössen prüfen und Bildschirmfotos für README/Startseite erstellen.
Aufruf: python3 tests/screens.py [app.html] [--bilder]
Prüft für 1920×1080, 1366×768, 1280×720, 1280×800, 1024×768: keine seitliche Scrollleiste,
Kopfzeile einzeilig, Comic-Seite sichtbar, Hilfe-Knopf erreichbar.
"""
import asyncio, sys, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
APP = pathlib.Path(args[0]).resolve() if args else ROOT / 'dist' / 'ALComic.html'
BILDER = '--bilder' in sys.argv
SIZES = [(1920, 1080), (1366, 768), (1280, 720), (1280, 800), (1024, 768)]
CHROME = '/usr/bin/google-chrome'
fails = []

async def setup(pg):
    await pg.goto(APP.as_uri()); await pg.wait_for_timeout(500)
    await pg.fill('#ncTitle', 'Der verschwundene Hamster')
    await pg.click('[data-act=ncMode][data-arg=pro]'); await pg.click('[data-act=ncCreate]'); await pg.wait_for_timeout(500)

async def main():
    async with async_playwright() as p:
        kw = {'executable_path': CHROME} if pathlib.Path(CHROME).exists() else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        for w, h in SIZES:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await setup(pg)
            for t in ['seiten', 'text', 'zeichnen', 'fertig']:
                await pg.click(f'[data-act=tab][data-arg={t}]'); await pg.wait_for_timeout(120)
                r = await pg.evaluate("""()=>{const hd=document.querySelector('header.top').getBoundingClientRect();
                  const pw=document.querySelector('#pageWrap').getBoundingClientRect();const hb=document.querySelector('#helpBtn').getBoundingClientRect();
                  return {hscroll:document.documentElement.scrollWidth>innerWidth,head:hd.height,page:pw.width>100&&pw.height>100,help:hb.right<=innerWidth&&hb.bottom<=innerHeight}}""")
                ok = not r['hscroll'] and r['head'] < 64 and r['page'] and r['help']
                print(('OK   ' if ok else 'FEHLER ') + f'{w}×{h} {t}: {r}')
                if not ok: fails.append(f'{w}x{h} {t}')
            await pg.close()
        if BILDER:
            out = ROOT / 'docs' / 'bilder'; out.mkdir(parents=True, exist_ok=True)
            pg = await b.new_page(viewport={'width': 1366, 'height': 768})
            await pg.goto(APP.as_uri()); await pg.wait_for_timeout(700)
            await pg.screenshot(path=str(out / 'start.png'))
            await setup(pg)
            box = await pg.locator('#page').bounding_box(); P = lambda x, y: (box['x'] + x, box['y'] + y)
            await pg.mouse.click(*P(100, 100)); await pg.click('[data-act=pnPat][data-arg=speed]')
            await pg.mouse.click(*P(box['width'] - 100, 100)); await pg.click('[data-act=pnPat][data-arg=halftone]'); await pg.click('[data-act=pnFill][data-arg="#cfe0ff"]' if False else '[data-act=pnFill] >> nth=5')
            await pg.screenshot(path=str(out / 'seiten.png'))
            await pg.evaluate("""async()=>{const c=document.createElement('canvas');c.width=900;c.height=600;const x=c.getContext('2d');const g=x.createLinearGradient(0,0,0,600);g.addColorStop(0,'#8ec5ff');g.addColorStop(.7,'#d8ecff');g.addColorStop(.7,'#7cc47a');g.addColorStop(1,'#4f9e4d');x.fillStyle=g;x.fillRect(0,0,900,600);
              x.fillStyle='#ffd23f';x.beginPath();x.arc(650,170,80,0,7);x.fill();x.fillStyle='#c0392b';x.fillRect(250,250,220,170);x.fillStyle='#7a2a1f';x.beginPath();x.moveTo(230,255);x.lineTo(360,150);x.lineTo(490,255);x.fill();
              const pn=page().panels[3];pn.img={src:c.toDataURL('image/jpeg',.9),iw:900,ih:600,zoom:1.5,ox:-40,oy:20,f:'none'};await asset(pn.img.src).p;renderUnder();enterCrop(3);}""")
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(out / 'foto.png'))
            await pg.click('[data-act=cropDone]')
            await pg.click('[data-act=tab][data-arg=text]')
            await pg.evaluate("""()=>{const pg=page(),b=bbox(pg.panels[0].pts),c=bbox(pg.panels[1].pts);
              pg.elements.push(newElement('caption',b.x+125,b.y+40,{text:'Montagmorgen in der 6b …'}));
              pg.elements.push(newElement('speech',b.x+b.w/2,b.y+150,{text:'Wo ist nur mein Hamster Fritz?'}));
              pg.elements.push(newElement('sfx',c.x+c.w/2,c.y+c.h/2,{...LETTERS[1],text:'PENG!'}));renderEls();}""")
            await pg.click('#panel [data-act=newEl][data-arg=thought]')
            await pg.screenshot(path=str(out / 'sprechblasen.png'))
            await pg.click('[data-act=tab][data-arg=zeichnen]')
            await pg.click('[data-act=tool][data-arg=pen]')
            pts = [(70, 420), (120, 380), (180, 420), (150, 480), (90, 470), (70, 420)]
            await pg.mouse.move(*P(*pts[0])); await pg.mouse.down()
            for x, y in pts[1:]:
                await pg.mouse.move(*P(x, y), steps=12); await pg.wait_for_timeout(25)
            await pg.mouse.up()
            await pg.click('#helpBtn'); await pg.hover('[data-act=tool][data-arg=select]'); await pg.wait_for_timeout(200)
            await pg.screenshot(path=str(out / 'zeichnen.png'))
            await pg.close()
            print('Bilder gespeichert in docs/bilder/')
        await b.close()
    print('\n' + ('ALLES OK' if not fails else 'FEHLER: ' + ', '.join(fails)))
    sys.exit(1 if fails else 0)

asyncio.run(main())
