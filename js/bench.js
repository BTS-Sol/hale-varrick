/* The test bench: hold to apply load, release and the material answers.
   The load moves through the rendered frames; past the limit the failure plays at 30 frames a second. */
(() => {
const S=window.HV_SPECIMENS,C=window.HV_CURVES,calm=matchMedia('(prefers-reduced-motion: reduce)'),fine=matchMedia('(hover:hover) and (pointer:fine)');
const net=navigator.connection||{},small=innerWidth<=900||net.saveData?'-s':'',W=400,H=112,benches=[];
const {max,min,round}=Math;
const smooth=pts=>{const o=[];for(let i=0;i<pts.length-1;i++){const p0=pts[max(i-1,0)],p1=pts[i],p2=pts[i+1],p3=pts[min(i+2,pts.length-1)];
  for(let k=0;k<12;k++){const t=k/12,q=j=>.5*(2*p1[j]+(p2[j]-p0[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(3*p1[j]-p0[j]-3*p2[j]+p3[j])*t*t*t);o.push([q(0),q(1)])}}o.push(pts.at(-1));return o};

document.querySelectorAll('.entry').forEach(el=>{
  const id=el.id,m=S[id],stage=el.querySelector('.stage'),still=stage.querySelector('img'),btn=el.querySelector('.load'),val=el.querySelector('.value'),say=el.querySelector('.say'),
    cv=el.querySelector('.curve'),c=cv.getContext('2d'),reel=new HVReel(stage.querySelector('canvas'),`assets/renders/${id}${small}.hvp`),
    curve=smooth(C[id]).map(([x,y])=>[8+x*376,H-14-y*84]),s={p:0,out:false,o:0,hold:false,dir:1,wait:0};
  let seen=false,dirty=true,last='',near=0;
  const css=getComputedStyle(el),ink=()=>css.getPropertyValue('--fg').trim(),line=()=>css.getPropertyValue('--line').trim(),room=()=>css.getPropertyValue('--room').trim();
  const fmt=()=>{const [,a,b,u,d]=m.read;if(a===null)return s.p>0&&!s.out?'<span class="cut"><span class="sr">Removed</span></span>':'None';
    const v=a+(b-a)*s.p,r=v.toFixed(d);return (+r<0?'−'+Math.abs(+r).toFixed(d):Number(r).toLocaleString('en-US',{minimumFractionDigits:d}))+u};
  const label=()=>{btn.querySelector('span').textContent=s.out?m.again:m.verb;if(ring)ring.lastChild.textContent=s.out?'Again':'Hold'};
  const tell=t=>{say.textContent=t;say.classList.toggle('end',s.out)};
  const reset=()=>{Object.assign(s,{p:0,out:false,o:0,dir:1});if(reel.dead)still.src=still.dataset.src;label();tell('');dirty=true};
  const press=()=>{reel.start();if(s.out)return reset();s.hold=true;s.dir=1;s.wait=0;s.from=performance.now();el.classList.add('on');if(!say.classList.contains('end'))tell('')};
  const release=()=>{if(!s.hold)return;s.hold=false;el.classList.remove('on');dirty=true;
    if(performance.now()-s.from<220)s.p=min(1,s.p+.1);   /* a tap counts as a short push */
    if(s.p>=1)return end();s.dir=-1;
    tell(s.p>m.elastic&&!m.heal?m.keep:m.back||m.keep)};
  const end=()=>{s.p=1;s.out=true;s.o=0;s.dir=1;s.hold=false;el.classList.remove('on');label();tell(m.end);if(reel.dead){still.dataset.src=still.src;still.src=`assets/renders/${id}-end.webp`}};
  const down=t=>e=>{if(e.button)return;e.preventDefault();btn.focus({preventScroll:true});try{t.setPointerCapture(e.pointerId)}catch{}press()};
  btn.addEventListener('pointerdown',down(btn));['pointerup','pointercancel','lostpointercapture'].forEach(n=>btn.addEventListener(n,release));
  btn.addEventListener('contextmenu',e=>e.preventDefault());
  btn.addEventListener('keydown',e=>{if((e.key===' '||e.key==='Enter')){e.preventDefault();if(!e.repeat)press()}});
  btn.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')release()});btn.addEventListener('blur',release);
  btn.addEventListener('click',e=>{if(e.detail===0&&!s.hold){press();release()}});   /* assistive technology */
  /* With a mouse the picture itself can be held. A ring follows the pointer and shows the load. */
  let ring=null;
  if(fine.matches){stage.classList.add('live');ring=document.createElement('div');ring.className='ring';ring.setAttribute('aria-hidden','true');
    ring.innerHTML='<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="46"/><circle class="arc" cx="50" cy="50" r="46" pathLength="1"/></svg><b>Hold</b>';stage.append(ring);
    stage.addEventListener('pointermove',e=>{const r=stage.getBoundingClientRect();ring.style.translate=`${e.clientX-r.left}px ${e.clientY-r.top}px`;ring.classList.add('show')});
    stage.addEventListener('pointerleave',()=>ring.classList.remove('show'));
    stage.addEventListener('pointerdown',down(stage));['pointerup','pointercancel','lostpointercapture'].forEach(n=>stage.addEventListener(n,release))}
  const size=()=>{const w=cv.clientWidth,k=min(devicePixelRatio||1,2);if(!w)return;cv.width=round(w*k);cv.height=round(w*k*H/W);dirty=true};
  new ResizeObserver(size).observe(cv);
  const paint=()=>{const k=cv.width/W;c.setTransform(k,0,0,k,0,0);c.clearRect(0,0,W,H);c.lineJoin='round';const E=curve.at(-1),y0=H-4;
    c.fillStyle=ink();c.fillRect(0,y0,W,1.5);
    const path=n=>{c.beginPath();for(let i=0;i<n;i++)i?c.lineTo(...curve[i]):c.moveTo(...curve[i])};
    c.strokeStyle=line();c.lineWidth=2;path(curve.length);c.stroke();
    const x=8+s.p*376;if(s.p>0){let n=curve.findIndex(p=>p[0]>=x);if(n<0)n=curve.length;c.strokeStyle=ink();c.lineWidth=4.5;path(max(n+1,2));c.stroke()}
    c.strokeStyle='#d9480f';if(s.out){c.lineWidth=2;c.setLineDash([5,4]);c.beginPath();c.moveTo(E[0],E[1]+9);c.lineTo(E[0],y0);c.stroke();c.setLineDash([]);c.fillStyle='#d9480f';c.beginPath();c.arc(...E,7.5,0,7);c.fill()}
    else{c.fillStyle=room();c.lineWidth=2;c.beginPath();c.arc(...E,6,0,7);c.fill();c.stroke()}
    if(ring){ring.classList.toggle('out',s.out);ring.style.setProperty('--p',s.p)}
    const f=fmt();if(f!==last){val.innerHTML=f;last=f}};
  const tick=dt=>{if(!seen)return;const was=s.p;near+=dt;if(near>.25)reel.start();
    if(s.hold){let q=s.p+dt/m.dur;
      if(!reel.dead){const have=reel.got?reel.got/reel.load:0;if(q>have){q=max(s.p,min(q,have));s.wait+=dt;if(s.wait>.6&&!say.textContent)tell('The sample is on its way up. One moment.')}else if(s.wait){s.wait=0;tell('')}}
      s.p=q;if(s.p>=1&&(reel.dead||reel.got>=reel.load))end()}
    else if(!s.out&&s.p>0&&(s.p<=m.elastic||m.heal))s.p=max(0,s.p-dt*(m.heal||1.7));
    if(s.out)s.o+=calm.matches?9:dt;
    reel.show(s.out?reel.load-1+round(s.o*30):round(s.p*(reel.load-1)),s.dir);
    if(dirty||s.p!==was||s.hold||s.out){paint();dirty=false}};
  el.querySelector('.panel small').textContent=m.read[0];label();benches.push(tick);
  new IntersectionObserver(e=>{seen=e.at(-1).isIntersecting;dirty=true;if(!seen){release();near=0;reel.drop()}},{rootMargin:'80px'}).observe(el);
});
if(benches.length){let t0=performance.now();const loop=t=>{const dt=min(.05,(t-t0)/1000);t0=t;benches.forEach(f=>f(dt));requestAnimationFrame(loop)};requestAnimationFrame(loop)}
})();
