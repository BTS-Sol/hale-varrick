"""python check.py <desktop|phone> <what> ... : drives the local site in Edge and saves screenshots.
what: hv-101 (hold, release, fail), hero (the bar at the top of the catalogue), triad-mirage (on the first page), home:<page>"""
import sys,asyncio,os; sys.stdout.reconfigure(encoding="utf8")
from playwright.async_api import async_playwright
OUT=os.path.expanduser('~/.hv-render/shots').replace('\\','/'); B=os.environ.get('BASE','http://127.0.0.1:8139/')
VP={'wide':dict(viewport={'width':1920,'height':1040}),'low':dict(viewport={'width':1366,'height':640}),'desktop':dict(viewport={'width':1440,'height':860}),'phone':dict(viewport={'width':390,'height':780},device_scale_factor=2,is_mobile=True,has_touch=True)}
STATE="""id=>{const e=document.getElementById(id),c=e.querySelector('.stage canvas,.scene canvas,.stack canvas');const v=e.querySelector('.value,#hero-kn');return [c.className,c.width,v&&v.textContent,(e.querySelector('.say,#hero-say')||{}).textContent,e.querySelector('.load')&&e.querySelector('.load').textContent]}"""
async def one(br,dev,what):
    cx=await br.new_context(**VP[dev]); pg=await cx.new_page(); err=[]; pg.on('console',lambda m:m.type=='error' and err.append(m.text)); pg.on('pageerror',lambda e:err.append('PAGEERROR '+str(e))); bad=[]; pg.on('response',lambda r:r.status>=400 and bad.append(r.url.split('/')[-1]))
    n=f'{OUT}/{dev}-{what.replace(":","-").replace(".html","")}'; log=[]
    shot=lambda k:pg.screenshot(path=f'{n}-{k}.jpg',type='jpeg',quality=82)
    try:
        if what.startswith('hv-') or what=='hero':
            await pg.goto(B+('catalogue.html#'+what if what!='hero' else 'catalogue.html')); await pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
            b=pg.locator(f'#{what} .load'); 
            if what!='hero' and dev=='phone': await pg.evaluate("id=>{const r=document.querySelector('#'+id+' .stage').getBoundingClientRect();scrollBy(0,r.top-90)}",what)
            await pg.wait_for_timeout(2500); await shot('0'); log.append(await pg.evaluate(STATE,what))
            dur=3 if what=='hero' else await pg.evaluate("id=>HV_SPECIMENS[id].dur",what)
            hold="id=>document.querySelector('#'+id+' .load').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:7,button:0}))"; up=hold.replace('pointerdown','pointerup')
            await pg.evaluate(hold,what); await pg.wait_for_timeout(int(dur*550)); await shot('1'); log.append(await pg.evaluate(STATE,what)); await pg.evaluate(up,what); await pg.wait_for_timeout(700); log.append(await pg.evaluate(STATE,what))
            await pg.evaluate(hold,what); await pg.wait_for_function("id=>{const e=document.getElementById(id);return e.querySelector('.say.end')||e.classList.contains('out')}",arg=what,timeout=int(dur*4000)); await pg.wait_for_timeout(200); await shot('2'); await pg.wait_for_timeout(1100); await pg.evaluate(up,what); await shot('3'); log.append(await pg.evaluate(STATE,what))
            await b.focus(); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); log.append(await pg.evaluate(STATE,what))
        elif what.startswith('triad'):
            await pg.goto(B+'index.html'); await pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
            for k,f in enumerate((0,.4,.8)): await pg.evaluate("([id,f])=>{const r=document.getElementById(id).getBoundingClientRect();scrollBy(0,r.top-68+f*Math.max(0,r.height-innerHeight+68))}",[what,f]); await pg.wait_for_timeout(1500 if not k else 800); await shot(str(k))
        else:
            page=what.split(':')[1] if ':' in what else 'index.html'; await pg.goto(B+page); await pg.evaluate("document.documentElement.style.scrollBehavior='auto'"); h=await pg.evaluate("document.documentElement.scrollHeight"); vh=VP[dev]['viewport']['height']; k=0; y=0
            step=int(os.environ.get('STEP',vh))
            while y<h and k<int(os.environ.get('MAX','14')): await pg.evaluate("y=>scrollTo(0,y)",y); await pg.wait_for_timeout(450); await shot(f'{k:02d}'); y+=step; k+=1
        log.append('overflow %s/%s'%tuple(await pg.evaluate("[document.documentElement.scrollWidth,innerWidth]")))
    except Exception as e: log.append('EXC '+str(e)[:300])
    print(dev,what,*log,'errors:',[e for e in err if '404' not in e],'missing:',len(set(bad)),sorted(set(bad))[:4],sep='\n  ',flush=True); await cx.close()
async def main():
    import http.server,threading,functools,socket
    class Sv(http.server.ThreadingHTTPServer): request_queue_size=128; daemon_threads=True
    class Hd(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a): pass
    global B
    if not os.environ.get('BASE'):
        sv=Sv(('127.0.0.1',0),functools.partial(Hd,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))); B=f'http://127.0.0.1:{sv.server_address[1]}/'; threading.Thread(target=sv.serve_forever,daemon=True).start()
    async with async_playwright() as p:
        br=await p.chromium.launch(channel='msedge',headless=True); s=asyncio.Semaphore(3)
        async def g(w):
            async with s: await one(br,sys.argv[1],w)
        await asyncio.gather(*map(g,sys.argv[2:])); await br.close()
asyncio.run(main())
