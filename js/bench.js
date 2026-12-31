/* The test bench: hold to apply load, release and the material answers. */
(() => {
const S=window.HV_SPECIMENS,C=window.HV_CURVES,calm=matchMedia('(prefers-reduced-motion: reduce)');
const W=400,H=300,CH=104,benches=[];
const smooth=pts=>{const o=[];for(let i=0;i<pts.length-1;i++){const p0=pts[max(i-1,0)],p1=pts[i],p2=pts[i+1],p3=pts[min(i+2,pts.length-1)];
  for(let k=0;k<12;k++){const t=k/12,q=j=>.5*(2*p1[j]+(p2[j]-p0[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(3*p1[j]-p0[j]-3*p2[j]+p3[j])*t*t*t);o.push([q(0),q(1)])}}o.push(pts.at(-1));return o};
const {max,min}=Math;

document.querySelectorAll('.bench').forEach(el=>{
  const id=el.dataset.id,m=S[id],cv=el.querySelector('canvas'),c=cv.getContext('2d'),btn=el.querySelector('.load'),val=el.querySelector('.value'),say=el.querySelector('.say'),
    curve=smooth(C[id]).map(([x,y])=>[26+x*338,H+CH-16-y*72]),s={p:0,out:false,o:0,t:0,a:0,hold:false};
  let seen=false,dirty=true,last='';
  const fmt=()=>{const [,a,b,u,d]=m.read;if(a===null)return s.p>0&&!s.out?'<span class="cut"><span class="sr">Removed</span></span>':'None';
    const v=a+(b-a)*s.p,r=v.toFixed(d);return (+r<0?'−'+Math.abs(+r).toFixed(d):Number(r).toLocaleString('en-US',{minimumFractionDigits:d}))+u};
  const label=()=>{btn.querySelector('span').textContent=s.out?m.again:m.verb};
  const tell=t=>{say.textContent=t;say.classList.toggle('end',s.out)};
  const press=()=>{if(s.out){Object.assign(s,{p:0,out:false,o:0});label();tell('');dirty=true;return}s.hold=true;s.from=performance.now();el.classList.add('on');if(!say.classList.contains('end'))tell('')};
  const release=()=>{if(!s.hold)return;s.hold=false;el.classList.remove('on');dirty=true;
    if(performance.now()-s.from<220)s.p=min(1,s.p+.1);   /* a tap counts as a short push */
    if(s.p>=1)return end();
    tell(s.p>m.elastic&&!m.heal?m.keep:m.back||m.keep)};
  const end=()=>{s.p=1;s.out=true;s.o=0;s.hold=false;el.classList.remove('on');label();tell(m.end)};
  btn.addEventListener('pointerdown',e=>{if(e.button)return;e.preventDefault();btn.focus({preventScroll:true});try{btn.setPointerCapture(e.pointerId)}catch{}press()});
  ['pointerup','pointercancel','lostpointercapture'].forEach(n=>btn.addEventListener(n,release));
  btn.addEventListener('contextmenu',e=>e.preventDefault());
  btn.addEventListener('keydown',e=>{if((e.key===' '||e.key==='Enter')){e.preventDefault();if(!e.repeat)press()}});
  btn.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')release()});btn.addEventListener('blur',release);
  btn.addEventListener('click',e=>{if(e.detail===0&&!s.hold){press();release()}});   /* assistive technology */
  const size=()=>{const w=cv.clientWidth,k=min(devicePixelRatio||1,2);cv.width=Math.round(w*k);cv.height=Math.round(w*k*(H+CH)/W);dirty=true};
  new ResizeObserver(size).observe(cv);
  const paint=()=>{const k=cv.width/W;c.setTransform(k,0,0,k,0,0);c.clearRect(0,0,W,H+CH);c.save();c.beginPath();c.rect(0,0,W,H-20);c.clip();m.draw(c,s);c.restore();
    c.lineJoin='round';c.lineCap='butt';const E=curve.at(-1),y0=H+CH-10;
    c.fillStyle='#101418';c.fillRect(18,y0,364,2);
    const path=n=>{c.beginPath();for(let i=0;i<n;i++)i?c.lineTo(...curve[i]):c.moveTo(...curve[i])};
    c.strokeStyle='#bcc8ce';c.lineWidth=2;path(curve.length);c.stroke();
    const x=26+s.p*338;if(s.p>0){let n=curve.findIndex(p=>p[0]>=x);if(n<0)n=curve.length;c.strokeStyle='#101418';c.lineWidth=5;path(Math.max(n+1,2));c.stroke()}
    if(s.out){c.strokeStyle='#d9480f';c.lineWidth=2;c.setLineDash([5,4]);c.beginPath();c.moveTo(E[0],E[1]+9);c.lineTo(E[0],y0);c.stroke();c.setLineDash([]);c.fillStyle='#d9480f';c.beginPath();c.arc(...E,8,0,7);c.fill()}
    else{c.fillStyle='#e3e9ec';c.strokeStyle='#d9480f';c.lineWidth=2;c.beginPath();c.arc(...E,6,0,7);c.fill();c.stroke()}
    const f=fmt();if(f!==last){val.innerHTML=f;last=f}};
  const tick=(dt,now)=>{if(!seen)return;const was=s.p;
    if(s.hold){s.p+=dt/m.dur;if(s.p>=1)end()}
    else if(!s.out&&s.p>0&&(s.p<=m.elastic||m.heal))s.p=max(0,s.p-dt*(m.heal||1.7));
    if(s.out)s.o+=calm.matches?9:dt;s.t=calm.matches?0:now/1000;if(m.spin&&!calm.matches)s.a+=m.spin(s)*dt;
    if(!calm.matches||dirty||s.p!==was||s.hold||s.out&&s.o<20){paint();dirty=false}};
  el.querySelector('.panel small').textContent=m.read[0];el.querySelector('.panel small').textContent=m.read[0];el.querySelector('.panel small').textContent=m.read[0];el.querySelector('.panel small').textContent=m.read[0];label();benches.push(tick);
  new IntersectionObserver(e=>{seen=e[0].isIntersecting;dirty=true;if(!seen)release()},{rootMargin:'60px'}).observe(el);
  document.fonts&&document.fonts.ready.then(()=>dirty=true);
});
if(benches.length){let t0=performance.now();const loop=t=>{const dt=min(.05,(t-t0)/1000);t0=t;benches.forEach(f=>f(dt,t));requestAnimationFrame(loop)};requestAnimationFrame(loop)}
})();
