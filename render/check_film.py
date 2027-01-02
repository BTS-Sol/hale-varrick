"""python check_film.py <out folder> [width x height ...] : opens the film on the home page and tries everything a visitor can do. BASE checks the live site."""
import sys,os,threading,functools,http.server
from playwright.sync_api import sync_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); OUT=sys.argv[1]; SIZES=sys.argv[2:] or ['1440x810','1920x950','390x844']; os.makedirs(OUT,exist_ok=True); BASE=os.environ.get('BASE')
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):                                   # byte ranges, as GitHub Pages serves them: without them a video cannot jump
        f=self.translate_path(self.path); q=self.headers.get('Range')
        if not q or not os.path.isfile(f): return super().do_GET()
        n=os.path.getsize(f); a,b=q.split('=')[1].split('-'); a=int(a); b=min(int(b or n-1),n-1); self.send_response(206); self.send_header('Content-Type',self.guess_type(f)); self.send_header('Accept-Ranges','bytes'); self.send_header('Content-Range',f'bytes {a}-{b}/{n}'); self.send_header('Content-Length',str(b-a+1)); self.end_headers(); h=open(f,'rb'); h.seek(a); self.wfile.write(h.read(b-a+1))
    def handle(self):
        try: super().handle()
        except (ConnectionError,OSError): pass
if not BASE: srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); BASE=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ok(n,c,x=''):
    global bad
    bad+=not c; print(('ok   ' if c else 'FAIL ')+n,x)
with sync_playwright() as p:
    b=p.chromium.launch(channel='msedge')
    for z in SIZES:
        w,h=map(int,z.split('x')); ph=min(w,h)<600; c=b.new_context(viewport=dict(width=w,height=h),has_touch=ph,is_mobile=ph,device_scale_factor=2 if ph else 1); g=c.new_page(); err=[]; net=[]; g.on('pageerror',lambda e:err.append(str(e))); g.on('response',lambda r:(net.append(r.url),err.append(f'{r.status} {r.url}') if r.status>=400 else 0)); g.goto(BASE+'index.html'); g.wait_for_timeout(1200); print('--',z)
        ok('no film data before the click',not any('.mp4' in u or '.vtt' in u for u in net)); ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth<=innerWidth'),g.evaluate('document.documentElement.scrollWidth')); g.screenshot(path=f'{OUT}/{z}-home.png')
        J=g.evaluate; st=lambda:J("(()=>{const v=document.querySelector('#film video');return {open:document.querySelector('#film').open,t:v.currentTime,p:v.paused,d:v.duration,m:v.muted,src:v.currentSrc.split('/').pop(),cap:document.querySelector('#film .cap').textContent,say:document.querySelector('#front-say').textContent,foc:document.activeElement.id}})()")
        g.click('#film-open'); g.wait_for_function("document.querySelector('#film video').currentTime>2.3",timeout=30000); s=st(); ok('plays with sound after one click',s['open'] and not s['p'] and not s['m'],s['src']); ok('first caption',s['cap']=='This is a steel bar.',s['cap']); ok('right file',('-720' in s['src'])==ph); g.screenshot(path=f'{OUT}/{z}-open.png')
        J("document.querySelector('#film video').currentTime=15"); g.wait_for_timeout(700); g.screenshot(path=f'{OUT}/{z}-count.png'); g.click('#film video',position=dict(x=w/2,y=60 if not ph else 40)); g.wait_for_timeout(300); ok('click pauses',st()['p']); g.screenshot(path=f'{OUT}/{z}-pause.png')
        r=J("(()=>{const B=[...document.querySelectorAll('#film .bar button,#film time,#film .run')].map(e=>e.getBoundingClientRect());return B.every(r=>r.left>=0&&r.right<=innerWidth+.5&&r.bottom<=innerHeight+.5)})()"); ok('controls inside the window',r)
        g.click('#film-sub'); ok('captions off',st()['cap']==''); g.click('#film-sub'); g.click('#film-mute'); ok('sound off',st()['m']); g.click('#film-mute'); g.click('#film-play'); g.wait_for_timeout(300); ok('plays on',not st()['p'])
        g.keyboard.press('Escape'); g.wait_for_timeout(900); s=st(); ok('Escape closes, focus returns',not s['open'] and s['foc']=='film-open',s['say'])
        g.click('#film-open'); g.wait_for_timeout(500); J("document.querySelector('#film video').currentTime=30"); g.wait_for_timeout(900); g.screenshot(path=f'{OUT}/{z}-mid.png'); g.mouse.move(w/2,h/2); g.click('#film-skip'); g.wait_for_timeout(900); ok('skip closes',not st()['open'],st()['say'])
        # the end: the bar dissolves into the Triad, which has waited open underneath and closes now
        at="(()=>{const c=document.querySelector('#front canvas');return c.width?[...c.getContext('2d').getImageData(c.width*(c.width>c.height?.73:.5),c.height*.2,1,c.height*.3).data].reduce((a,b)=>a+b):0})()"
        g.wait_for_timeout(3600); closed=J(at); g.click('#film-open'); g.wait_for_timeout(1300); opened=J(at); ok('Triad opens under the film',abs(opened-closed)>300,f'{closed} {opened}')
        J("(()=>{const v=document.querySelector('#film video');v.currentTime=v.duration-1.6})()"); g.wait_for_timeout(1100); g.screenshot(path=f'{OUT}/{z}-last.png'); g.wait_for_function("document.querySelector('#film').classList.contains('out')",timeout=9000); g.wait_for_timeout(450); g.screenshot(path=f'{OUT}/{z}-fade.png')
        g.wait_for_function("!document.querySelector('#film').open",timeout=9000); g.wait_for_timeout(200); ok('ends by itself on the page',J('scrollY')==0,st()['say']); g.screenshot(path=f'{OUT}/{z}-after.png'); g.wait_for_timeout(3600); ok('Triad has closed again',abs(J(at)-closed)<60,J(at)); g.screenshot(path=f'{OUT}/{z}-closed.png')
        ok('no errors',not err,err[:3]); c.close()
    b.close()
print('failures:',bad)
