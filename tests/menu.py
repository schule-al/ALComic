"""Rechtsklick-Menüs, Kopieren/Einfügen und Löschen mit Entf/Rücktaste.
Aufruf: python3 tests/menu.py [app.html]
"""
import asyncio, sys, pathlib, tempfile
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'dist' / 'ALComic.html'
TMP = pathlib.Path(tempfile.mkdtemp())
CHROME = '/usr/bin/google-chrome'
def make_photo():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (600, 400), (120, 190, 250)); ImageDraw.Draw(im).ellipse((200, 100, 400, 300), fill=(250, 200, 60)); im.save(TMP / 'photo.jpg')
fails=[]
def check(n,ok,i=''):
    print(('OK   ' if ok else 'FEHLER ')+n+(f'  ({i})' if i else ''))
    if not ok: fails.append(n)
async def m():
  async with async_playwright() as p:
    make_photo();kw={'executable_path':CHROME} if pathlib.Path(CHROME).exists() else {};b=await p.chromium.launch(args=['--no-sandbox'],**kw)
    pg=await b.new_page(viewport={'width':1366,'height':768});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(APP.as_uri());await pg.wait_for_timeout(500)
    await pg.click('[data-act=ncMode][data-arg=pro]');await pg.click('[data-act=ncCreate]');await pg.wait_for_timeout(400)
    box=await pg.locator('#page').bounding_box();P=lambda x,y:(box['x']+x,box['y']+y)
    # photo via context menu
    await pg.mouse.click(*P(100,100),button='right');await pg.wait_for_timeout(100)
    check('Menü auf Bildfenster', await pg.locator('#ctx').count()==1, await pg.locator('#ctx').inner_text())
    async with pg.expect_file_chooser() as fc: await pg.click('#ctx button:has-text("Foto einfügen")')
    await (await fc.value).set_files(str(TMP/'photo.jpg'));await pg.wait_for_timeout(900)
    check('Foto drin, Anpassen offen', await pg.evaluate('!!page().panels[0].img && cropIdx===0'))
    await pg.keyboard.press('Delete');await pg.wait_for_timeout(200)
    check('Entf im Foto-anpassen löscht Foto', await pg.evaluate('!page().panels[0].img && cropIdx===-1'))
    await pg.keyboard.press('Control+z');await pg.wait_for_timeout(200)
    check('Rückgängig holt Foto zurück', await pg.evaluate('!!page().panels[0].img'))
    await pg.mouse.click(*P(100,100));await pg.wait_for_timeout(100)
    await pg.keyboard.press('Backspace');await pg.wait_for_timeout(200)
    check('Rücktaste löscht Foto im ausgewählten Fenster', await pg.evaluate('!page().panels[0].img'))
    await pg.keyboard.press('Control+z');await pg.wait_for_timeout(200)
    await pg.mouse.click(*P(100,100),button='right');await pg.click('#ctx button:has-text("Foto entfernen")')
    check('Rechtsklick: Foto entfernen', await pg.evaluate('!page().panels[0].img'))
    # elements
    await pg.click('[data-act=tab][data-arg=text]')
    await pg.click('#panel [data-act=newEl][data-arg=speech]')
    eb=await pg.locator('.el.sel').bounding_box()
    await pg.mouse.click(eb['x']+eb['width']/2,eb['y']+eb['height']/2,button='right')
    t=await pg.locator('#ctx').inner_text()
    check('Menü auf Sprechblase', 'Löschen' in t and 'Kopieren' in t, t.replace('\n',' | ')[:120])
    await pg.click('#ctx button:has-text("Kopieren")')
    await pg.mouse.click(*P(200,450),button="right");await pg.click("#ctx button:has-text(\"Hier einfügen\")")
    check('Einfügen', await pg.evaluate('page().elements.length')==2)
    await pg.keyboard.press('Delete');await pg.wait_for_timeout(100)
    check('Entf löscht Blase', await pg.evaluate('page().elements.length')==1)
    await pg.mouse.click(eb['x']+eb['width']/2,eb['y']+eb['height']/2);await pg.keyboard.press('Escape')
    await pg.mouse.click(*P(30,box['height']-15))
    eb=await pg.locator('.el').bounding_box();await pg.mouse.click(eb['x']+eb['width']/2,eb['y']+5)
    await pg.keyboard.press('Backspace');await pg.wait_for_timeout(100)
    check('Rücktaste löscht Blase', await pg.evaluate('page().elements.length')==0)
    # shape in draw tab: right-click works without select tool
    await pg.click('[data-act=tab][data-arg=zeichnen]');await pg.click('[data-act=tool][data-arg=arrow]')
    await pg.mouse.move(*P(250,380));await pg.mouse.down();await pg.mouse.move(*P(330,440),steps=6);await pg.mouse.up()
    await pg.mouse.click(*P(290,410),button='right')
    check('Menü auf Pfeil (beim Zeichnen)', 'PFEIL' in (await pg.locator('#ctx').inner_text()).upper())
    await pg.click('#ctx button:has-text("Löschen")')
    check('Pfeil gelöscht', await pg.evaluate('page().elements.length')==0)
    # float delete with Delete
    await pg.click('[data-act=tool][data-arg=pen]')
    await pg.mouse.move(*P(80,420));await pg.mouse.down()
    for x,y in [(140,400),(180,440),(120,470)]:
        await pg.mouse.move(*P(x,y),steps=10);await pg.wait_for_timeout(20)
    await pg.mouse.up()
    await pg.click('[data-act=tool][data-arg=select]')
    await pg.mouse.move(*P(60,370));await pg.mouse.down();await pg.mouse.move(*P(200,500),steps=6);await pg.mouse.up()
    await pg.keyboard.press('Delete');await pg.wait_for_timeout(100)
    ink=await pg.evaluate("(()=>{const d=layers.ink.getContext('2d').getImageData(0,0,cvW,cvH).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i])n++;return n})()")
    check('Entf löscht ausgewählten Bereich', ink==0, ink)
    # escape closes menu, page list menu
    await pg.mouse.click(*P(200,500),button='right');await pg.keyboard.press('Escape')
    check('Esc schliesst Menü', await pg.locator('#ctx').count()==0)
    await pg.locator('.pg').first.click(button='right')
    check('Menü in Seitenliste', 'Seite kopieren' in await pg.locator('#ctx').inner_text())
    await pg.click('#ctx button:has-text("Seite kopieren")');await pg.wait_for_timeout(500)
    check('Seite kopiert', await pg.evaluate('comic.pages.length')==2)
    check('Keine JS-Fehler', not errs, errs)
    await b.close()
  print('ALLES OK' if not fails else 'FEHLER: '+', '.join(fails))
  sys.exit(1 if fails else 0)
asyncio.run(m())
