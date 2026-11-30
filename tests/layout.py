"""Werkzeug «Selber aufteilen»: Seite zerschneiden, Vorlage speichern, wiederfinden.
Aufruf: python3 tests/layout.py [app.html]
"""
import asyncio, sys, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'dist' / 'ALComic.html'
CHROME = '/usr/bin/google-chrome'
fails=[]
def check(n,ok,i=''):
    print(('OK   ' if ok else 'FEHLER ')+n+(f'  ({i})' if i else ''))
    if not ok: fails.append(n)
async def drag(pg,a,b,steps=12):
    await pg.mouse.move(*a);await pg.mouse.down();await pg.mouse.move(*b,steps=steps);await pg.mouse.up();await pg.wait_for_timeout(120)
async def m():
  async with async_playwright() as p:
    kw={'executable_path':CHROME} if pathlib.Path(CHROME).exists() else {};b=await p.chromium.launch(args=['--no-sandbox'],**kw)
    pg=await b.new_page(viewport={'width':1366,'height':900});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(APP.as_uri());await pg.wait_for_timeout(500)
    await pg.click('[data-act=ncMode][data-arg=easy]');await pg.click('[data-act=ncCreate]');await pg.wait_for_timeout(400)
    check('Knopf «Selber aufteilen» im Einfach-Modus', await pg.locator('#panel [data-act=layoutNew]').count()==1)
    await pg.click('#panel [data-act=layoutNew]');await pg.wait_for_timeout(200)
    check('Editor offen mit 1 Fenster', await pg.evaluate('!!LE && LE.polys.length===1'))
    bx=await pg.locator('#leSvg').bounding_box()
    # viewBox wird eingepasst -> Seitenfläche berechnen
    s=min(bx['width']/794,bx['height']/1123);ox=bx['x']+(bx['width']-794*s)/2;oy=bx['y']+(bx['height']-1123*s)/2
    P=lambda x,y:(ox+x*s,oy+y*s)
    await drag(pg,P(10,400),P(780,412))   # fast waagrecht -> rastet ein
    n=await pg.evaluate('LE.polys.length');ys=await pg.evaluate('LE.polys.map(q=>q.map(p=>p[1]))')
    check('Waagrechter Schnitt teilt in 2', n==2, str(n))
    check('Fast gerade Linie rastet waagrecht ein', all(len(set(round(v,3) for v in q))==2 for q in ys), str(ys))
    await drag(pg,P(400,700),P(405,1100))  # senkrecht im unteren Fenster
    check('Senkrechter Schnitt unten -> 3 Fenster', await pg.evaluate('LE.polys.length')==3)
    await drag(pg,P(100,100),P(700,330))   # schräg im oberen Fenster
    check('Schräger Schnitt -> 4 Fenster', await pg.evaluate('LE.polys.length')==4)
    await drag(pg,P(300,300),P(305,302))   # zu kurz
    check('Zu kurze Linie schneidet nicht', await pg.evaluate('LE.polys.length')==4)
    await pg.click('[data-act=leUndo]')
    check('Rückgängig', await pg.evaluate('LE.polys.length')==3)
    await drag(pg,P(100,100),P(700,330))
    await pg.click('[data-act=leTool][data-arg=del]');await pg.mouse.click(*P(200,1000));await pg.wait_for_timeout(120)
    check('Fenster löschen', await pg.evaluate('LE.polys.length')==3)
    await pg.click('[data-act=leTool][data-arg=cut]')
    await pg.fill('#leName','Meine Actionseite')
    await pg.click('[data-act=leSave]');await pg.wait_for_timeout(300)
    check('Editor zu, Seite hat 3 Fenster', await pg.evaluate("$('#modal').classList.contains('hidden') && page().panels.length===3"))
    check('Seite verwendet Vorlage', await pg.evaluate("isMyLayout(page().layout) && getLayout(page().layout).name==='Meine Actionseite'"))
    check('Vorlage im Browser gespeichert', await pg.evaluate("userLayouts().length===1"))
    check('Vorlage im Comic (Datei) enthalten', await pg.evaluate("comic.layouts.length===1"))
    check('Vorlage in Liste «Eigene Aufteilungen»', await pg.locator('#panel .mylays [data-act=layout]').count()==1)
    # Abstand ändern wendet Vorlage neu an
    await pg.evaluate("{const p=page();p.gutter=30;applyLayout(p,p.layout);}")
    check('Abstand ändern behält Vorlage', await pg.evaluate("page().panels.length===3"))
    # neue Seite mit Vorlage
    lid=await pg.evaluate('page().layout')
    await pg.evaluate(f"{{const p=newPage('{lid}');comic.pages.push(p);}}")
    check('Neue Seite mit eigener Vorlage', await pg.evaluate("comic.pages[1].panels.length===3"))
    # Querformat: Vorlage passt auch
    await pg.evaluate("save()");await pg.wait_for_timeout(500)
    # neu laden: Vorlage auf der Startseite
    await pg.reload();await pg.wait_for_timeout(600)
    check('Nach Neuladen auf Startseite', await pg.locator('#modal .mylays [data-act=ncLayout]').count()==1)
    await pg.click('#modal .mylays [data-act=ncLayout]');await pg.click('[data-act=ncFmt][data-arg=l]');await pg.click('[data-act=ncCreate]');await pg.wait_for_timeout(400)
    check('Querformat-Comic mit eigener Vorlage', await pg.evaluate("comic.format==='l' && page().panels.length===3 && isMyLayout(page().layout)"))
    # Datei auf anderem Computer: Browser-Speicher leer, Vorlage kommt aus der Datei zurück
    data=await pg.evaluate("JSON.stringify(comic)")
    await pg.evaluate("localStorage.clear()")
    await pg.evaluate(f"openComicData(migrate(JSON.parse({data!r})))");await pg.wait_for_timeout(400)
    check('Vorlage reist in der Comic-Datei mit', await pg.evaluate("userLayouts().length===1"))
    # Start-Editor (ohne offene Seite)
    await pg.evaluate("renderStart()");await pg.wait_for_timeout(300)
    await pg.click('#modal [data-act=layoutNew]');await pg.wait_for_timeout(200)
    check('Editor von Startseite (Querformat)', await pg.evaluate("LE.from==='start' && $('#leSvg').viewBox.baseVal.width===1123"))
    await pg.click('[data-act=leCancel]');await pg.wait_for_timeout(300)
    check('Abbrechen zurück zur Startseite', await pg.locator('#modal [data-act=ncCreate]').count()==1)
    # Löschen
    pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    await pg.click('#modal .mylays .lay-del',force=True);await pg.wait_for_timeout(300)
    check('Vorlage gelöscht', await pg.evaluate("userLayouts().length===0"))
    check('Comic behält Vorlage, weil Seite sie nutzt', await pg.evaluate("comic.layouts.length===1"))
    await pg.click('#modal [data-act=closeModal]');await pg.wait_for_timeout(200)
    await pg.screenshot(path='/tmp/pt/after.png')
    check('Keine JS-Fehler', not errs, '; '.join(errs))
    await b.close()
asyncio.run(m())
print('\n'+('ALLES OK' if not fails else f'{len(fails)} FEHLER: '+', '.join(fails)));sys.exit(1 if fails else 0)
