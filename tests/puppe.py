"""Gliederpuppe im Profi-Modus: Pose ändern, aufs Blatt legen, wieder bearbeiten, Druck.
Aufruf: python3 tests/puppe.py [app.html] [--bilder]
"""
import asyncio, sys, pathlib, math
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
args=[a for a in sys.argv[1:] if not a.startswith('--')]
APP = pathlib.Path(args[0]).resolve() if args else ROOT / 'dist' / 'ALComic.html'
BILDER='--bilder' in sys.argv
CHROME = '/usr/bin/google-chrome'
fails=[]
def check(n,ok,i=''):
    print(('OK   ' if ok else 'FEHLER ')+n+(f'  ({i})' if i else ''))
    if not ok: fails.append(n)
async def m():
  async with async_playwright() as p:
    kw={'executable_path':CHROME} if pathlib.Path(CHROME).exists() else {};b=await p.chromium.launch(args=['--no-sandbox'],**kw)
    pg=await b.new_page(viewport={'width':1440,'height':900});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(APP.as_uri());await pg.wait_for_timeout(500)
    await pg.click('[data-act=ncMode][data-arg=pro]');await pg.click('[data-act=ncCreate]');await pg.wait_for_timeout(400)
    await pg.click('[data-act=tab][data-arg=skizze]');await pg.wait_for_timeout(200)
    check('6 Figuren im Skizzen-Bereich', await pg.locator('#panel [data-act=dollNew]').count()==6)
    await pg.click('#panel [data-act=dollNew][data-arg=manga]');await pg.wait_for_timeout(300)
    check('Editor offen (Manga)', await pg.evaluate("!!DE && DE.d.body==='manga' && $$('#deSvg [data-j]').length>20"))
    check('10 Posen', await pg.locator('[data-act=dePose]').count()==10)
    # Unterarm links anklicken und ziehen: Hand soll der Maus folgen
    await pg.click('[data-act=deStraight]');await pg.click('[data-act=deYaw][data-arg="0"]');await pg.wait_for_timeout(100)
    sp=lambda j:pg.evaluate(f"(()=>{{const{{S}}=deFrame(),{{P}}=dollPose(DE.d),q=m3v(dollView(DE.d),P['{j}']);const svg=$('#deSvg'),pt=svg.createSVGPoint();pt.x=q[0]*S;pt.y=-q[1]*S;const r=pt.matrixTransform(svg.getScreenCTM());return[r.x,r.y];}})()")
    el_=await sp('lEl');ha=await sp('lHa')
    mid=[(el_[0]+ha[0])/2,(el_[1]+ha[1])/2]
    hit=await pg.evaluate(f"(document.elementFromPoint({mid[0]},{mid[1]})||{{}}).dataset?.j")
    check('Unterarm getroffen', hit=='lEl', str(hit))
    # Ziel: Unterarm waagrecht nach aussen (Bildschirm rechts, linke Seite der Figur bei Vorderansicht)
    L=math.hypot(ha[0]-el_[0],ha[1]-el_[1])
    await pg.mouse.move(*mid);await pg.mouse.down()
    for k in range(1,13):
        a=k/12*math.pi/2;await pg.mouse.move(el_[0]+L*.5*math.sin(a),el_[1]+L*.5*math.cos(a))
    await pg.mouse.up();await pg.wait_for_timeout(100)
    ha2=await sp('lHa')
    check('Hand folgt der Maus', ha2[0]-el_[0]>L*.8 and abs(ha2[1]-el_[1])<L*.25, f'{ha2} vs {el_}')
    check('Regler zeigen Gelenk', await pg.locator('#deJoint input[data-dej]').count()==3)
    await pg.click('[data-act=deUndo]');ha3=await sp('lHa')
    check('Rückgängig im Editor', abs(ha3[1]-ha[1])<3, f'{ha3} {ha}')
    await pg.click('[data-act=dePose][data-arg=rennen]');await pg.click('[data-act=deBody][data-arg=held]');await pg.wait_for_timeout(150)
    check('Pose bleibt beim Figurwechsel', await pg.evaluate("DE.d.body==='held' && !!DE.d.pose.lKn && DE.d.pose.lKn[0]===78"))
    # Ansicht drehen per Hintergrund
    box=await pg.locator('#deSvg').bounding_box()
    await pg.mouse.move(box['x']+15,box['y']+15);await pg.mouse.down();await pg.mouse.move(box['x']+115,box['y']+15,steps=5);await pg.mouse.up()
    check('Hintergrund ziehen dreht die Ansicht', await pg.evaluate("Math.abs(DE.d.yaw-0)>30"))
    check('Ansicht-Knopf nicht mehr markiert', await pg.locator('.deview .btn.on').count()==0)
    if BILDER: await pg.wait_for_timeout(500);await pg.screenshot(path=str(ROOT/'docs'/'bilder'/'puppe-editor.png'))
    await pg.click('[data-act=deSave]');await pg.wait_for_timeout(300)
    check('Puppe auf dem Blatt', await pg.evaluate("page().elements.filter(e=>e.type==='doll').length===1 && $$('#page .dolls [data-did]').length===1"))
    check('Puppe ausgewählt, Werkzeug Auswählen', await pg.evaluate("selEl() && selEl().type==='doll' && dt.tool==='select' && tab==='skizze'"))
    check('Puppe unter den Zeichen-Ebenen', await pg.evaluate("(()=>{const k=[...$('#page').children];return k.indexOf($('#page .dolls'))<k.indexOf(layers.sketch)})()"))
    # verschieben
    r=await pg.locator('#page .elements .el.t-doll').bounding_box();x0=await pg.evaluate("selEl().x")
    await pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);await pg.mouse.down();await pg.mouse.move(r['x']+r['width']/2+60,r['y']+r['height']/2,steps=5);await pg.mouse.up()
    check('Puppe verschieben', await pg.evaluate(f"selEl().x>{x0}+30 && Math.abs(parseFloat($('#page .dolls [data-did]').style.left)-selEl().x)<.5"))
    # Spiegeln und Farbe
    await pg.click('#panel [data-act=dollMirror]');await pg.click('#panel [data-act=dollLook][data-arg=blau]');await pg.wait_for_timeout(100)
    check('Spiegeln und Farbe', await pg.evaluate("(()=>{const d=page().elements[0].doll;return d.look==='blau'&&d.pose.rKn&&d.pose.rKn[0]===78})()"))
    # Doppelklick öffnet wieder
    r=await pg.locator('#page .elements .el.t-doll').bounding_box()
    await pg.mouse.dblclick(r['x']+r['width']/2,r['y']+r['height']/2);await pg.wait_for_timeout(300)
    check('Doppelklick öffnet Editor', await pg.evaluate("!!DE && DE.elId===page().elements[0].id && DE.d.body==='held'"))
    await pg.click('[data-act=dePose][data-arg=sitzen]');await pg.click('[data-act=deSave]');await pg.wait_for_timeout(300)
    check('Änderung übernommen, keine zweite Puppe', await pg.evaluate("page().elements.length===1 && page().elements[0].doll.pose.lHip[0]===-88"))
    # Druck ohne Puppe, mit Skizze
    px=await pg.evaluate("""(async()=>{const el=page().elements[0];const cx=Math.round(el.x+el.w/2),cy=Math.round(el.y+el.h*.3);
      const a=await renderPageCanvas(page(),1,{sketch:false}),b=await renderPageCanvas(page(),1,{sketch:true});
      const w=x=>{const d=x.getContext('2d').getImageData(el.x|0,el.y|0,el.w|0,el.h|0).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]<235||d[i+2]<235)n++;return n;};return[w(a),w(b)];})()""")
    check('Beim Drucken ohne Puppe, mit «Skizze mitdrucken» dabei', px[0]<px[1]*0.2 and px[1]>500, str(px))
    # Ebene Skizze ausblenden blendet Puppe aus
    await pg.evaluate("comic.layerVis.sketch=false;applyLayerVis()")
    check('Skizze ausblenden versteckt Puppe', await pg.evaluate("$('#page .dolls').style.display==='none'"))
    await pg.evaluate("comic.layerVis.sketch=true;applyLayerVis()")
    # Rechtsklick-Menü
    r=await pg.locator('#page .elements .el.t-doll').bounding_box()
    await pg.mouse.click(r['x']+r['width']/2,r['y']+r['height']/2,button='right');await pg.wait_for_timeout(150)
    check('Rechtsklick: Pose ändern', await pg.evaluate("[...$$('#ctx button')].some(b=>b.textContent.includes('Pose und Figur ändern'))"))
    await pg.keyboard.press('Escape')
    # Speichern und neu laden
    await pg.evaluate("save()");await pg.wait_for_timeout(600);await pg.reload();await pg.wait_for_timeout(600)
    await pg.click('#modal [data-act=openComic] >> nth=0')
    await pg.wait_for_timeout(500)
    ok=await pg.evaluate("!!comic && page().elements.some(e=>e.type==='doll' && e.doll.body==='held')")
    check('Puppe nach Neuladen noch da', ok)
    if BILDER and ok:
        await pg.evaluate("setTab('skizze');selId=null;renderEls();renderPanel()");await pg.wait_for_timeout(300)
        await pg.screenshot(path=str(ROOT/'docs'/'bilder'/'puppe-seite.png'))
    check('Keine JS-Fehler', not errs, '; '.join(errs))
    await b.close()
asyncio.run(m())
print('\n'+('ALLES OK' if not fails else f'{len(fails)} FEHLER: '+', '.join(fails)));sys.exit(1 if fails else 0)
