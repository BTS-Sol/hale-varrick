(() => {
const $=(q,r=document)=>r.querySelector(q),$$=(q,r=document)=>[...r.querySelectorAll(q)];
/* Menu */
const nav=$('#nav'),menu=$('#menu');
if(menu){const set=o=>{nav.classList.toggle('open',o);menu.setAttribute('aria-expanded',o);menu.textContent=o?'Close':'Menu'};
  menu.addEventListener('click',()=>set(!nav.classList.contains('open')));$$('#links a').forEach(a=>a.addEventListener('click',()=>set(false)));
  addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){set(false);menu.focus()}})}

if(nav&&document.body.classList.contains('over')){const f=()=>nav.classList.toggle('solid',scrollY>innerHeight*.6);addEventListener('scroll',f,{passive:true});f()}

const calm=matchMedia('(prefers-reduced-motion: reduce)'),light=(navigator.connection||{}).saveData,narrow=innerWidth<=900,A='assets/renders/';
const {min,max,round}=Math;

/* A link into the page lands exactly, even when typefaces arrive after the jump */
if(location.hash){const t=document.getElementById(location.hash.slice(1));let moved=false;['wheel','touchstart','keydown','pointerdown'].forEach(n=>addEventListener(n,()=>moved=true,{once:true,passive:true}));
  addEventListener('load',()=>document.fonts.ready.then(()=>requestAnimationFrame(()=>{if(t&&!moved)t.scrollIntoView({behavior:'instant'})})))}

/* Triads. The large pictures, unless the visitor is saving data. Without them the closed block stands still */
const slow=light||/2g|3g/.test((navigator.connection||{}).effectiveType),triadReel=(st,f,keep)=>new HVReel($('canvas',st),A+f+(slow?'-s':'')+'.hvp',keep),
  still=(st,f)=>{const i=$('img',st),c=A+f+'-closed.webp';$$('source',st).forEach(e=>e.remove());if(!i.src.endsWith(c))i.src=c};

/* The first picture of the home page closes by itself. Under the film it opens again and waits for its end */
const front=$('#front');
if(front&&!calm.matches){
  const st=$('.stack',front),tall=matchMedia('(max-aspect-ratio:1/1)'),file=()=>'front'+(tall.matches?'-p':'');let r=triadReel(st,file(),14),p=0,pause=.7,raf=0,t0=0,held=false;
  const loop=t=>{const dt=min(.05,(t-t0)/1000);t0=t;raf=0;if(r.dead)return still(st,file());
    if(r.got){if(pause>0)pause-=dt;else if(!held){const q=min(1,p+dt/2.6);if(q*(r.load-1)<=r.got-1)p=q}
      r.show(round((p<.5?2*p*p:1-2*(1-p)*(1-p))*(r.load-1)),held?-1:1)}
    if(held?r.at!==0:p<1||r.at<r.load-1)raf=requestAnimationFrame(loop)};
  const run=()=>{if(!raf){t0=performance.now();raf=requestAnimationFrame(loop)}};
  r.start();run();
  tall.addEventListener('change',()=>{$('canvas',st).classList.remove('up');r.drop(true);r=triadReel(st,file(),14);p=0;r.start();run()});   /* a turned phone gets the other picture */
  document.addEventListener('hv-film',e=>{held=e.detail;if(held){p=0}else pause=1.1;r.start();run()})}

/* The headline of the catalogue is the first specimen: the test bar and the words fail together */
const hero=$('#hero');
if(hero){
  const btn=$('#hero-load'),lab=$('span',btn),say=$('#hero-say'),ink=$('#hero-ink'),kn=$('#hero-kn'),tall=matchMedia('(max-aspect-ratio:4/5)').matches,
    reel=new HVReel($('.scene canvas'),A+(tall?'hero-p':'hero')+(light||(!tall&&narrow)?'-s':'')+'.hvp',26);
  let p=0,hold=false,out=false,from=0,raf=0,t0=0,o=0,dir=1,wait=0;
  const show=()=>{ink.style.strokeDashoffset=1-p;kn.textContent=round(412*p)+' kN';hero.style.setProperty('--p',p.toFixed(4));const j=hold&&p>.55&&!calm.matches?(p-.55)*7:0;hero.style.setProperty('--jx',(Math.random()-.5)*j+'px');hero.style.setProperty('--jy',(Math.random()-.5)*j+'px');
    reel.show(out?reel.load-1+round(o*30):round(p*(reel.load-1)),dir)};
  const end=()=>{p=1;o=calm.matches?9:0;dir=1;out=true;hold=false;hero.classList.remove('on');hero.classList.add('out');lab.textContent='Repair the headline';say.textContent='It failed at the limit, as announced.'};
  const loop=t=>{const dt=min(.05,(t-t0)/1000);t0=t;
    if(hold){let q=p+dt/3;const have=reel.dead?1:reel.got?reel.got/reel.load:0;if(q>have){q=max(p,min(q,have));wait+=dt;if(wait>.6)say.textContent='The sample is on its way up. One moment.'}else if(wait){wait=0;say.textContent=''}p=q;if(p>=1)end()}
    else if(out)o+=dt;else p=max(0,p-dt*1.5);
    show();raf=(hold||(out&&o<2.2)||(!out&&(p>0||reel.at>0)))?requestAnimationFrame(loop):0};
  const go=()=>{if(!raf){t0=performance.now();raf=requestAnimationFrame(loop)}};
  const press=()=>{reel.start();if(out){out=false;p=0;hero.classList.remove('out');lab.textContent='Hold to apply load';say.textContent='';go();return}hold=true;dir=1;wait=0;from=performance.now();say.textContent='';hero.classList.add('on');go()};
  const release=()=>{if(!hold)return;hold=false;dir=-1;hero.classList.remove('on');if(performance.now()-from<220){p=min(1,p+.12);if(p>=1){end();return go()}}say.textContent=p>.5?'It recovered. It looked worried.':'It recovered fully.';go()};
  btn.addEventListener('pointerdown',e=>{if(e.button)return;e.preventDefault();btn.focus({preventScroll:true});try{btn.setPointerCapture(e.pointerId)}catch{}press()});
  ['pointerup','pointercancel','lostpointercapture','blur'].forEach(n=>btn.addEventListener(n,release));btn.addEventListener('contextmenu',e=>e.preventDefault());
  btn.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();if(!e.repeat)press()}});btn.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')release()});
  btn.addEventListener('click',e=>{if(e.detail===0&&!hold){press();release()}});
  if(!light)addEventListener('load',()=>setTimeout(()=>{if(scrollY<innerHeight)reel.start()},300));show()}

/* Index of materials: pointing at a name puts the sample on the stage and runs it to its limit */
const peek=$('.peek');
if(peek&&matchMedia('(min-width:901px)').matches){
  const img=$('img',peek),cv=$('canvas',peek),name=$('b',peek),code=$('span',peek),S=window.HV_SPECIMENS,night=['hv-201','hv-202','hv-203','hv-204','hv-302','hv-403'];
  let reel=null,now='',t=0,t0=0,raf=0,seen=false,wait=0;
  const loop=x=>{raf=0;if(!seen||!reel)return;const dt=min(.05,(x-t0)/1000);t0=x;const d=S[now].dur,n=reel.n,l=reel.load;
    if(reel.got>4){const i=t<d?round(t/d*(l-1)):l-1+round((t-d)*30);if(i<reel.got)t+=dt;if(t>d+(n-l)/30+1.6)t=0;reel.show(min(i,n-1),1)}
    raf=requestAnimationFrame(loop)};
  const run=()=>{if(!raf&&seen&&reel){t0=performance.now();raf=requestAnimationFrame(loop)}};
  const pick=a=>{const id=a.dataset.id;$$('.index .at').forEach(e=>e.classList.remove('at'));a.classList.add('at');if(id===now)return;now=id;
    if(reel){reel.drop(true);reel=null}cv.classList.remove('up');img.src=A+id+'-key.webp';name.textContent=$('b',a).textContent;code.textContent=id.toUpperCase();peek.classList.toggle('night',night.includes(id));
    clearTimeout(wait);if(!calm.matches&&!light)wait=setTimeout(()=>{t=0;reel=new HVReel(cv,A+id+'-s.hvp');reel.start();run()},220)};
  const rows=$$('.index a[data-id]');rows.forEach(a=>{a.addEventListener('pointerenter',()=>pick(a));a.addEventListener('focus',()=>pick(a))});
  new IntersectionObserver(e=>{seen=e.at(-1).isIntersecting;if(seen){if(!now)pick(rows[0]);run()}}).observe(peek)}

/* Triads: the screen stays while the three layers close. On its own page (.lone) the closed block opens and names them */
const stacks=$$('.triad').map(el=>{const st=$('.stack',el);return {el,st,pin:$('.pin',el),id:el.dataset.triad,lone:el.classList.contains('lone'),r:triadReel(st,'triad-'+el.dataset.triad,18),last:-1,on:false}});
if(stacks.length&&!calm.matches){
  const io=new IntersectionObserver(es=>es.forEach(e=>{const s=stacks.find(s=>s.el===e.target);s.on=e.isIntersecting;if(s.on)s.r.start();else s.r.drop()}),{rootMargin:'60% 0px'});stacks.forEach(s=>io.observe(s.el));
  const step=()=>{for(const s of stacks){if(!s.on)continue;if(s.r.dead){still(s.st,'triad-'+s.id);continue}if(!s.r.got)continue;
      const b=s.el.getBoundingClientRect(),h=s.pin.offsetHeight,q=max(0,min(1,(nav.offsetHeight-b.top)/max(1,b.height-h)/.8)),p=s.lone?1-q:q,i=round(p*(s.r.load-1));
      if(s.r.got<s.r.load&&i>=s.r.got)continue;
      s.pin.style.setProperty('--p',p.toFixed(3));s.r.show(i,i>=s.last?1:-1);s.last=i}
    requestAnimationFrame(step)};requestAnimationFrame(step)}

/* The rail beside the catalogue */
const entries=$$('.entry');
if(entries.length&&matchMedia('(min-width:1100px)').matches){
  const rail=document.createElement('nav');rail.className='rail';rail.setAttribute('aria-label','Materials on this page');
  rail.innerHTML=entries.map(e=>`<a href="#${e.id}"><span>${$('h3',e).textContent}</span></a>`).join('');document.body.append(rail);
  const links=[...rail.children],mark=()=>{const y=innerHeight*.45;let k=-1;entries.forEach((e,i)=>{const b=e.getBoundingClientRect();if(b.top<=y&&b.bottom>y)k=i});links.forEach((a,i)=>a.classList.toggle('at',i===k));
    rail.classList.toggle('show',entries[0].getBoundingClientRect().top<innerHeight*.5&&entries.at(-1).getBoundingClientRect().bottom>innerHeight*.5)};
  addEventListener('scroll',mark,{passive:true});mark()}

/* Removed passages */
const note=$('#note');let asked=0,hide;
const lines=['You have not been cleared to read this.','Still not cleared.','The length of the mark bears no relation to the length of the passage. You were told this.','Your persistence has been noted, and filed.'];
document.addEventListener('click',e=>{const b=e.target.closest('button.cut');if(!b||!note)return;note.textContent=b.dataset.answer||lines[Math.min(asked++,lines.length-1)];note.classList.add('show');clearTimeout(hide);hide=setTimeout(()=>note.classList.remove('show'),4200)});

/* The logo of TNS becomes the one it had before, and comes back. The stripes and the hull plates have the same slope:
   the short stripes and the first long one become plates, the second long one splits into the frames of the plate that is still missing.
   Every shape is a list of points, one list for each logo. They move along the height first and then along the width, so that no two plates touch. */
const tns=$('#tns');
if(tns){const K=Math.tan(Math.PI/9),mark=$('.mark',tns),[a,b]=tns.querySelectorAll('clipPath path'),say=$('#tns-was'),rest=mark.getAttribute('d');
  const S=(x,y)=>(19.23+.9615*(18.2+x-y*K)).toFixed(2)+' '+(1.92+.9615*y).toFixed(2),T=([x,y])=>{const v=(y*5.1111+2.08)/.9615;return[(x*5.1111-19.23)/.9615-18.2+v*K,v]};
  const ease=q=>(q=Math.min(1,Math.max(0,q)))<.5?4*q**3:1-(2-2*q)**3/2;
  const line=(p,q,n)=>Array.from({length:n},(_,i)=>[p[0]+(q[0]-p[0])*i/(n-1),p[1]+(q[1]-p[1])*i/(n-1)]);
  const arc=(x,y,r,f,t,n=32)=>Array.from({length:n},(_,i)=>{const w=(f+(t-f)*i/(n-1))*Math.PI/180;return[x+r*Math.cos(w),y+r*Math.sin(w)]});
  const shapes=[[[[0,0],...line([4.26,0],[0,11.7],32)],[[0,0],...arc(0,0,48,0,90)]],
    [[[3.03,18],...line([7.28,18],[13.83,0],26),...line([13.83,0],[9.58,0],6)],[[0,100],...arc(0,100,48,0,-90)]],
    [[[26,18],...line([22.18,18],[26,7.51],32)],[[100,100],...arc(100,100,48,180,270)]],
    ...[46,36,24,12].map((r,i)=>{const l=19.16+i*1.0625,m=l+1.0625+(i<3?.3:0);return[[...line([l,0],[l-6.55,18],32),...line([m-6.55,18],[m,0],32)],[...arc(100,0,r+2.25,180,90),...arc(100,0,r-2.25,90,180)]]})
  ].map(([p,q])=>[p.map(T),q]);
  let at=0,frame,back;
  const draw=()=>{const h=ease(at/.72),w=ease((at-.28)/.72);mark.setAttribute('d',at?shapes.map(([p,q])=>'M'+p.map((c,i)=>S(c[0]+(q[i][0]-c[0])*w,c[1]+(q[i][1]-c[1])*h)).join('L')+'Z').join(''):rest);
    const e=136+616*ease(at),t=e+60*K,u=e-60*K;b.setAttribute('d',`M-60-10H${t}L${u} 110H-60Z`);a.setAttribute('d',`M${t}-10H900V110H${u}Z`)};
  const go=to=>{cancelAnimationFrame(frame);const from=at,t0=performance.now();tns.classList.toggle('was',!!to);if(calm.matches){at=to;return draw()}
    const step=t=>{at=to?Math.min(1,from+Math.max(0,t-t0)/700):Math.max(0,from-Math.max(0,t-t0)/700);draw();if(at!==to)frame=requestAnimationFrame(step)};frame=requestAnimationFrame(step)};
  tns.addEventListener('click',()=>{clearTimeout(back);say.textContent='Formerly Stellar Shipyards. We knew them when they were smaller.';say.classList.add('show');go(1);back=setTimeout(()=>{go(0);say.classList.remove('show');back=setTimeout(()=>say.textContent='',300)},3000)})}

/* Enquiries. Nothing is sent and nothing is stored. */
const form=$('#enquiry');
if(form){const r=$('#reply'),msg=$('#e-msg'),err=$('#e-err');
  const say={orders:['Your enquiry has been read.','An adviser has been assigned to you. The adviser already knows.'],testing:['Your enquiry has been read.','Please send us the material. Please do not inform the manufacturer. We will do so in good time.'],batch:['Your enquiry has been read.','Quality Assurance has reviewed the batch and found it to be within its limits. It is now reviewing yours.'],partner:['Your application is being examined.','Applicants are tested to the same standard as our materials. You may notice some pressure.'],classified:['We are unable to confirm that you asked.','We will contact you.'],complaint:['We regret to hear that you found the limit.','It is printed on the sheet. Please include the fragments.']};
  form.addEventListener('submit',e=>{e.preventDefault();if(!msg.value.trim()){err.textContent='Describe what the material must withstand.';msg.setAttribute('aria-invalid','true');msg.focus();return}
    err.textContent='';msg.removeAttribute('aria-invalid');const [a,b]=say[$('#e-topic').value];$('h3',r).textContent=a;$('p',r).textContent=b;form.hidden=true;r.hidden=false;msg.value='';r.focus()});
  $('#e-again').addEventListener('click',()=>{r.hidden=true;form.hidden=false;msg.focus()})}
})();
