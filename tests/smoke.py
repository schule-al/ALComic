"""Funktionstest für ALComic (headless Chrome, Playwright).
Aufruf: python3 tests/smoke.py [pfad/zur/app.html]
Prüft: Start, neuer Comic, Seiten/Fotos/Filter, Drehbuch, Sprechblasen, eigenes Geräusch-Wort,
Foto anpassen (Ausschnitt), Zeichnen, Formen auswählen und verschieben, Bereich auswählen, Rückgängig, Export, Hilfe-Modus, Speichern/Öffnen.
"""
import asyncio, sys, pathlib, tempfile
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'dist' / 'ALComic.html'
TMP = pathlib.Path(tempfile.mkdtemp())
CHROME = '/usr/bin/google-chrome'

def make_images():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (600, 400), (120, 190, 250)); d = ImageDraw.Draw(im)
    d.ellipse((200, 100, 400, 300), fill=(250, 200, 60), outline=(40, 30, 20), width=6)
    im.save(TMP / 'photo.jpg')
    im2 = Image.new('RGB', (300, 300), (255, 255, 255)); d = ImageDraw.Draw(im2)
    d.ellipse((60, 60, 240, 240), fill=(230, 60, 90)); im2.save(TMP / 'fig.png')

fails = []
def check(name, ok, info=''):
    print(('OK   ' if ok else 'FEHLER ') + name + (f'  ({info})' if info else ''))
    if not ok: fails.append(name)

async def main():
    make_images()
    async with async_playwright() as p:
        kw = {'executable_path': CHROME} if pathlib.Path(CHROME).exists() else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        pg = await b.new_page(viewport={'width': 1366, 'height': 768}, accept_downloads=True)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'fonts.g' not in m.text else None)
        await pg.goto(APP.as_uri()); await pg.wait_for_timeout(600)
        check('Startseite', await pg.locator('.hero h1').inner_text() == 'ALComic')
        await pg.fill('#ncTitle', 'Hamster-Alarm')
        await pg.click('[data-act=ncMode][data-arg=pro]')
        await pg.click('[data-act=ncCreate]'); await pg.wait_for_timeout(500)
        check('Comic erstellt', await pg.input_value('#title') == 'Hamster-Alarm')
        box = await pg.locator('#page').bounding_box()
        P = lambda x, y: (box['x'] + x, box['y'] + y)
        # Seiten: Foto + Filter + Muster + Teilen
        await pg.mouse.click(*P(100, 120))
        async with pg.expect_file_chooser() as fc: await pg.click('[data-act=pnPhoto]')
        await (await fc.value).set_files(str(TMP / 'photo.jpg')); await pg.wait_for_timeout(900)
        check('Foto anpassen startet', await pg.evaluate('cropIdx') == 0)
        check('Blasser Teil ausserhalb', await pg.locator('#crop image[mask]').count() == 1)
        hd = await pg.locator('#crop .hd').nth(2).bounding_box()
        await pg.mouse.move(hd['x'] + 5, hd['y'] + 5); await pg.mouse.down()
        await pg.mouse.move(hd['x'] + 420, hd['y'] + 300, steps=10); await pg.mouse.up(); await pg.wait_for_timeout(300)
        z = await pg.evaluate('zoom')
        check('Ansicht zoomt heraus, ganzes Foto sichtbar', z < 1, f'zoom {z:.2f}')
        cb = await pg.locator('#crop .cbox').bounding_box()
        check('Ganzes Foto im Fenster der App', cb['x'] >= 0 and cb['y'] >= 0 and cb['x'] + cb['width'] <= 1366 and cb['y'] + cb['height'] <= 768)
        oy0 = await pg.evaluate('page().panels[0].img.oy')
        await pg.mouse.move(cb['x'] + cb['width'] / 2, cb['y'] + cb['height'] / 2); await pg.mouse.down()
        await pg.mouse.move(cb['x'] + cb['width'] / 2, cb['y'] + cb['height'] / 2 + 50, steps=8); await pg.mouse.up()
        check('Foto verschieben', await pg.evaluate('page().panels[0].img.oy') > oy0 + 20)
        await pg.click('[data-act=pnFilter][data-arg=comic]'); await pg.wait_for_timeout(600)
        await pg.click('[data-act=cropDone]'); await pg.wait_for_timeout(200)
        check('Fertig: zurück zur normalen Ansicht', await pg.evaluate('cropIdx') == -1 and await pg.evaluate('zoom') == 1)
        await pg.click('[data-act=pnPat][data-arg=lines]')
        check('Foto im Bildfenster', await pg.evaluate('!!page().panels[0].img'))
        await pg.mouse.click(*P(box['width'] - 100, 120))
        await pg.click('[data-act=pnSplit][data-arg=h]')
        check('Fenster teilen', await pg.evaluate('page().panels.length') == 7)
        # Drehbuch
        await pg.click('[data-act=tab][data-arg=drehbuch]')
        for k, t in [('caption', 'Es war ein ganz normaler Montag.'), ('speech', 'Wo ist nur mein Hamster Fritz?')]:
            await pg.click(f'[data-act=lineAdd][data-arg={k}]'); await pg.locator('.sl textarea').last.fill(t)
        await pg.click('[data-act=distribute]'); await pg.wait_for_timeout(200)
        check('Drehbuch verteilt', await pg.evaluate('page().elements.length') == 2)
        # Sprechblasen + eigenes Wort
        await pg.click('[data-act=tab][data-arg=text]')
        await pg.click('#panel [data-act=newEl][data-arg=thought]')
        await pg.click('#panel [data-act=stkSet][data-arg=manga]')
        await pg.click('#panel [data-act=newSticker][data-arg=chibifroh]')
        check('Manga-Sticker eingefügt', await pg.evaluate("page().elements.at(-1).stk") == 'chibifroh')
        await pg.click('#panel [data-act=elStk][data-arg=glitzer]')
        check('Sticker wechseln', await pg.evaluate("page().elements.at(-1).stk") == 'glitzer')
        await pg.click('#panel [data-act=stkSet][data-arg=comic]')
        await pg.click('#panel [data-act=newSticker][data-arg=herz]')
        await pg.mouse.click(*P(40, box['height'] - 30))
        await pg.fill('#sfxWord', 'PENG!')
        await pg.click('#panel [data-act=newSfx][data-arg="1"]')
        check('Eigenes Geräusch-Wort', await pg.evaluate("page().elements.at(-1).text") == 'PENG!')
        el = pg.locator('.el.sel'); eb = await el.bounding_box()
        await pg.mouse.click(*P(40, box['height'] - 30))
        await pg.click('#panel [data-act=newEl][data-arg=speech]')
        eb = await pg.locator('.el.sel').bounding_box()
        await pg.mouse.click(eb['x'] + eb['width'] / 2, eb['y'] + eb['height'] / 2); await pg.wait_for_timeout(100)
        await pg.keyboard.type('Ich habe ihn gefunden!')
        await pg.mouse.click(*P(40, box['height'] - 30))
        check('Text direkt in Blase', await pg.evaluate("page().elements.some(e=>e.text==='Ich habe ihn gefunden!')"))
        # Zeichnen
        await pg.click('[data-act=tab][data-arg=zeichnen]')
        async def stroke(pts):
            await pg.mouse.move(*P(*pts[0])); await pg.mouse.down()
            for x, y in pts[1:]:
                await pg.mouse.move(*P(x, y), steps=10); await pg.wait_for_timeout(20)
            await pg.mouse.up()
        await stroke([(80, 420), (140, 400), (180, 440), (120, 470)])
        ink = await pg.evaluate("(()=>{const d=layers.ink.getContext('2d').getImageData(0,0,cvW,cvH).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i])n++;return n})()")
        check('Tusche zeichnet', ink > 500, ink)
        await pg.click('[data-act=tool][data-arg=arrow]')
        await stroke([(250, 380), (330, 440)])
        check('Pfeil ist ein Objekt', await pg.evaluate("page().elements.some(e=>e.type==='shape'&&e.kind==='arrow')"))
        # Auswählen: Pfeil verschieben
        await pg.click('[data-act=tool][data-arg=select]')
        x0 = await pg.evaluate("page().elements.find(e=>e.kind==='arrow').x")
        sb = await pg.locator('.el.t-shape').bounding_box()
        await pg.mouse.move(sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 2); await pg.mouse.down()
        await pg.mouse.move(sb['x'] + sb['width'] / 2 + 60, sb['y'] + sb['height'] / 2, steps=6); await pg.mouse.up()
        x1 = await pg.evaluate("page().elements.find(e=>e.kind==='arrow').x")
        check('Pfeil auswählen und verschieben', x1 > x0 + 30, f'{x0:.0f} -> {x1:.0f}')
        check('Eigenschaften der Form', await pg.locator('#panel .sec.sel').count() == 1)
        # Bereich auswählen und verschieben (gezeichnete Linie)
        await pg.mouse.click(*P(60, box['height'] - 20))
        await stroke([(60, 370), (200, 500)])
        check('Bereich ausgewählt', await pg.evaluate('!!float'))
        fb = await pg.locator('.float').bounding_box()
        await pg.mouse.move(fb['x'] + fb['width'] / 2, fb['y'] + fb['height'] / 2); await pg.mouse.down()
        await pg.mouse.move(fb['x'] + fb['width'] / 2, fb['y'] + fb['height'] / 2 + 80, steps=6); await pg.mouse.up()
        await pg.click('[data-act=tool][data-arg=pen]')
        check('Bereich abgesetzt', await pg.evaluate('!float'))
        await pg.click('#bUndo')
        ink2 = await pg.evaluate("(()=>{const d=layers.ink.getContext('2d').getImageData(0,0,cvW,cvH).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i])n++;return n})()")
        check('Rückgängig nach Verschieben', abs(ink2 - ink) < ink * 0.1, f'{ink} / {ink2}')
        # Ausmalen
        await pg.click('[data-act=tab][data-arg=ausmalen]')
        await pg.click('[data-act=tool][data-arg=fill]'); await pg.mouse.click(*P(300, 600))
        # Hilfe-Modus
        await pg.click('#helpBtn')
        await pg.hover('[data-act=tool][data-arg=fill]'); await pg.wait_for_timeout(150)
        tip = await pg.locator('#helpTip').inner_text()
        check('Hilfe erklärt Werkzeug', 'Farbeimer' in tip, tip[:40])
        n = await pg.evaluate('page().elements.length')
        await pg.click('[data-act=tool][data-arg=pencil]')
        check('Hilfe-Modus ändert nichts', await pg.evaluate("dt.tool") == 'fill')
        await pg.click('[data-act=tab][data-arg=fertig]')
        check('Schritte gehen im Hilfe-Modus', await pg.evaluate('tab') == 'fertig')
        await pg.keyboard.press('Escape')
        check('Esc beendet Hilfe', not await pg.evaluate('HP.on'))
        # Export
        async with pg.expect_download() as dl: await pg.click('#panel [data-act=png]')
        d = await dl.value
        check('PNG-Export', d.suggested_filename.startswith('Hamster-Alarm_Seite-1_'), d.suggested_filename)
        async with pg.expect_download() as dl: await pg.click('header [data-act=saveFile]')
        d = await dl.value; await d.save_as(TMP / 'x.alcomic')
        check('Datei speichern', d.suggested_filename.endswith('.alcomic'), d.suggested_filename)
        await pg.evaluate("window.print=()=>{window.__p=document.querySelectorAll('#printArea img').length}")
        await pg.click('[data-act=printTpl][data-arg=color]'); await pg.wait_for_timeout(1200)
        check('Ausmal-Vorlage drucken', await pg.evaluate('window.__p') == 1)
        # Einfach-Modus
        await pg.click('[data-act=mode][data-arg=easy]')
        check('Einfach-Modus', await pg.locator('.step').count() == 4)
        # Bibliothek + erneut öffnen
        await pg.click('header #bLib'); await pg.wait_for_timeout(1500)
        await pg.click('[data-act=openComic]'); await pg.wait_for_timeout(800)
        check('Wieder öffnen', await pg.evaluate('page().elements.length') >= 8)
        # Datei öffnen
        await pg.click('header #bLib'); await pg.wait_for_timeout(800)
        async with pg.expect_file_chooser() as fc: await pg.click('#modal [data-act=openFile]')
        await (await fc.value).set_files(str(TMP / 'x.alcomic')); await pg.wait_for_timeout(800)
        check('Datei öffnen', await pg.evaluate('comic.title') == 'Hamster-Alarm')
        import re
        html = APP.read_text()
        emo = re.findall('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\uFE0F]', html)
        check('Keine Emojis in der App-Datei', not emo, ''.join(sorted(set(emo)))[:40])
        check('Keine JS-Fehler', not errs, '; '.join(errs)[:300])
        await b.close()
    print('\n' + ('ALLES OK' if not fails else f'{len(fails)} FEHLER: ' + ', '.join(fails)))
    sys.exit(1 if fails else 0)

asyncio.run(main())
