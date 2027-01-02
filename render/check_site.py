"""python check_site.py : every link and anchor, the addresses that have moved, two clicks from the first page to every material of a Triad,
what loads before anyone scrolls, and the still pictures for visitors who prefer no motion. BASE checks the live site."""
import sys,os,re,threading,functools,http.server
from playwright.sync_api import sync_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); BASE=os.environ.get('BASE'); bad=0
PAGES=[f[:-5] for f in sorted(os.listdir(ROOT)) if f.endswith('.html')]; SET={'bulwark':('106','102','101'),'mirage':('204','202','201'),'hearth':('401','301','303'),'vigil':('403','302','402')}
def ok(n,c,x=''):
    global bad
    bad+=not c; print(('ok   ' if c else 'FAIL ')+n,x)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def handle(self):
        try: super().handle()
        except OSError: pass
T={p:open(f'{ROOT}/{p}.html',encoding='utf8').read() for p in PAGES}; ID={p:re.findall(r'\sid="([^"]+)"',t) for p,t in T.items()}; miss=[]
for p,t in T.items():
    if len(ID[p])!=len(set(ID[p])): miss.append((p,'id used twice'))
    for h in re.findall(r'(?:href|src|data-src|data-captions)="([^"]+)"',t)+[c.split()[0] for l in re.findall(r'srcset="([^"]+)"',t) for c in l.split(',')]:
        if re.match(r'https?:|data:',h): continue
        f,_,a=h.partition('#'); f=f.split('?')[0]; q=(f or p+'.html')
        if not os.path.exists(f'{ROOT}/{q}') or a and a not in ID[q[:-5]]: miss.append((p,h))
ok('headquarters on Ganymede, everywhere',not [p for p,t in T.items() if 'Ceres' in t]); ok('all links, anchors and files',not miss,miss[:6]); v={}
for t in T.values():
    for x in re.findall(r'(?:css|js)/[\w.]+\?v=\d+',t): v.setdefault(x.split('?')[0],set()).add(x)
ok('one version number per file',all(len(x)==1 for x in v.values()),[x for x in v.values() if len(x)>1])
if not BASE: srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge')
    for w,h in ((1440,860),(390,780)):
        if len(sys.argv)>1 and str(w) not in sys.argv: continue
        ph=w<600; c=b.new_context(viewport=dict(width=w,height=h),is_mobile=ph,has_touch=ph,device_scale_factor=2 if ph else 1); g=c.new_page(); err=[]; net=[]; g.on('pageerror',lambda e:err.append(str(e))); g.on('response',lambda r:(net.append(r),err.append(f'{r.status} {r.url}') if r.status>=400 else 0)); print('--',w)
        g.goto(BASE+'index.html'); g.wait_for_timeout(1500); seq=[r.url.split('/')[-1] for r in net if '.hvp' in r.url]; kb=sum(int(r.headers.get('content-length') or 0) for r in net)//1024
        ok('only the first sequence loads before scrolling',len(seq)==1,f'{seq} {kb} KB in all'); r=g.locator('#front .stack').bounding_box(); ok('a Triad stands in the first window',r['y']>=0 and r['y']+r['height']*.86<=h,r)
        for p in PAGES:
            g.goto(f'{BASE}{p}.html'); g.wait_for_timeout(150); n=g.evaluate('document.documentElement.scrollWidth'); k=g.locator('h1').count(); ok(f'{p}: no sideways scroll, one h1',n<=w and k==1,(n,k))
        for o,n in dict({'catalogue.html#triads':'index.html#triads','index.html#history':'company.html#history','index.html#divisions':'company.html#divisions','index.html#materials':'catalogue.html#materials'},**{f'catalogue.html#triad-{t}':t+'.html' for t in SET}).items():
            g.goto('about:blank'); g.goto(BASE+o); g.wait_for_url('**/'+n,timeout=5000); g.wait_for_timeout(700); a=n.partition('#')[2]; y=g.evaluate("a=>a?Math.round(document.getElementById(a).getBoundingClientRect().top):0",a); ok('moved: '+o,-25<=y<=110,f'-> {n} at {y}')
        for t,ms in SET.items():
            g.goto(BASE+'index.html'); g.locator(f'#triad-{t} .btn').click(); g.wait_for_url(f'**/{t}.html'); got=[]
            for m in ms: g.goto(f'{BASE}{t}.html'); g.locator(f'.trio a[href$="hv-{m}"]').click(); g.wait_for_url(f'**/catalogue.html#hv-{m}'); g.wait_for_timeout(500); y=g.evaluate("m=>document.getElementById('hv-'+m).getBoundingClientRect().top",m); back=g.locator(f'#hv-{m} .used').get_attribute('href'); got.append(abs(y-68)<40 and back==t+'.html')
            ok(f'{t}: one click to its page, one more to each material, and back',all(got),got)
        g.goto(BASE+'index.html'); g.locator('#tns').scroll_into_view_if_needed(); g.wait_for_timeout(700); q="[...document.querySelectorAll('#partnerships h3,#supply h2')].map(e=>Math.round(e.getBoundingClientRect().top+scrollY))"; d="document.querySelector('#tns .mark').getAttribute('d')"; was,y=g.evaluate(d),g.evaluate(q)
        g.click('#tns'); g.wait_for_timeout(1100); mid=g.evaluate(d)!=was and 'Formerly' in g.text_content('#tns-was') and g.evaluate(q)==y; g.wait_for_timeout(3200); ok('the logo of TNS changes, comes back, and nothing moves',mid and g.evaluate(d)==was and not g.text_content('#tns-was'))
        g.goto(BASE+'company.html'); g.click('.form .cut'); ok('the inspector gets his own answer','no longer with the Office' in g.text_content('#note'))
        ok('no errors',not err,err[:3]); c.close()
        c=b.new_context(viewport=dict(width=w,height=h),reduced_motion='reduce'); g=c.new_page(); net=[]; g.on('request',lambda r:net.append(r.url)); g.goto(BASE+'index.html'); g.wait_for_timeout(600); g.evaluate("document.querySelectorAll('.stack img').forEach(i=>i.loading='eager')"); g.wait_for_timeout(400); q=g.evaluate("[...document.querySelectorAll('.stack img')].every(i=>i.currentSrc.endsWith('closed.webp'))"); ok('no motion: closed stills, no sequence',q and not any('.hvp' in u for u in net)); c.close()
    b.close()
print('failures:',bad); sys.exit(bad>0)
