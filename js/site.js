(() => {
const $=(q,r=document)=>r.querySelector(q),$$=(q,r=document)=>[...r.querySelectorAll(q)];
/* Menu */
const nav=$('#nav'),menu=$('#menu');
if(menu){const set=o=>{nav.classList.toggle('open',o);menu.setAttribute('aria-expanded',o);menu.textContent=o?'Close':'Menu'};
  menu.addEventListener('click',()=>set(!nav.classList.contains('open')));$$('#links a').forEach(a=>a.addEventListener('click',()=>set(false)));
  addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){set(false);menu.focus()}})}

/* The headline is the first specimen */
const hero=$('#hero');
if(hero){
  const btn=$('#hero-load'),lab=$('span',btn),say=$('#hero-say'),ink=$('#hero-ink'),svg=$('#hero-curve'),calm=matchMedia('(prefers-reduced-motion: reduce)');
  let p=0,hold=false,out=false,from=0,raf=0,t0=0,len=1;
  const show=()=>{ink.style.strokeDashoffset=len*(1-p);hero.style.setProperty('--p',p.toFixed(4));const j=hold&&p>.55&&!calm.matches?(p-.55)*7:0;hero.style.setProperty('--jx',(Math.random()-.5)*j+'px');hero.style.setProperty('--jy',(Math.random()-.5)*j+'px')};
  const end=()=>{p=1;out=true;hold=false;hero.classList.add('out');lab.textContent='Repair the headline';say.textContent='It failed at the limit, as announced.';show()};
  const loop=t=>{const dt=Math.min(.05,(t-t0)/1000);t0=t;if(hold){p+=dt/3;if(p>=1)end()}else if(!out)p=Math.max(0,p-dt*1.5);show();raf=(hold||(!out&&p>0))?requestAnimationFrame(loop):0};
  const go=()=>{if(!raf){t0=performance.now();raf=requestAnimationFrame(loop)}};
  const press=()=>{if(out){out=false;p=0;hero.classList.remove('out');lab.textContent='Hold to apply load';say.textContent='';show();return}hold=true;from=performance.now();say.textContent='';hero.classList.add('on');go()};
  const release=()=>{if(!hold)return;hold=false;hero.classList.remove('on');if(performance.now()-from<220){p=Math.min(1,p+.12);if(p>=1)return end()}say.textContent=p>.5?'It recovered. It looked worried.':'It recovered fully.';go()};
  btn.addEventListener('pointerdown',e=>{if(e.button)return;e.preventDefault();btn.focus({preventScroll:true});try{btn.setPointerCapture(e.pointerId)}catch{}press()});
  ['pointerup','pointercancel','lostpointercapture','blur'].forEach(n=>btn.addEventListener(n,release));btn.addEventListener('contextmenu',e=>e.preventDefault());
  btn.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();if(!e.repeat)press()}});btn.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')release()});
  btn.addEventListener('click',e=>{if(e.detail===0&&!hold){press();release()}});
  /* The logo curve, redrawn to fit whatever width the page has */
  const fit=()=>{const w=svg.clientWidth,h=svg.clientHeight,sw=Math.max(11,Math.min(24,w*.021)),r=sw*1.05,X=x=>x/280*(w-r-8),Y=y=>r+6+(y-26)/202*(h-r-10),
      d=`M${X(-10)} ${Y(274)}L${X(66)} ${Y(82)}C${X(75)} ${Y(56)} ${X(92)} ${Y(66)} ${X(110)} ${Y(52)}C${X(152)} ${Y(18)} ${X(226)} ${Y(16)} ${X(280)} ${Y(82)}`;
    svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.style.setProperty('--sw',sw);$('.ghost',svg).setAttribute('d',d);ink.setAttribute('d',d);$('.base',svg).setAttribute('d',`M0 ${h-1.5}H${w}`);
    const c=$('circle',svg);c.setAttribute('cx',X(280));c.setAttribute('cy',Y(82));c.setAttribute('r',r);$('.fall',svg).setAttribute('d',`M${X(280)} ${Y(82)+r+8}V${h-3}`);len=ink.getTotalLength();ink.style.strokeDasharray=len;show()};
  new ResizeObserver(fit).observe(svg);fit();
}

/* Removed passages */
const note=$('#note');let asked=0,hide;
const lines=['You have not been cleared to read this.','Still not cleared.','The length of the mark bears no relation to the length of the passage. You were told this.','Your persistence has been noted, and filed.'];
document.addEventListener('click',e=>{if(!e.target.closest('button.cut')||!note)return;note.textContent=lines[Math.min(asked++,lines.length-1)];note.classList.add('show');clearTimeout(hide);hide=setTimeout(()=>note.classList.remove('show'),4200)});

/* Enquiries. Nothing is sent and nothing is stored. */
const form=$('#enquiry');
if(form){const r=$('#reply'),msg=$('#e-msg'),err=$('#e-err');
  const say={orders:['Your enquiry has been read.','An adviser has been assigned to you. The adviser already knows.'],testing:['Your enquiry has been read.','Please send us the material. Please do not inform the manufacturer. We will do so in good time.'],batch:['Your enquiry has been read.','Quality Assurance has reviewed the batch and found it to be within its limits. It is now reviewing yours.'],partner:['Your application is being examined.','Applicants are tested to the same standard as our materials. You may notice some pressure.'],classified:['We are unable to confirm that you asked.','We will contact you.'],complaint:['We regret to hear that you found the limit.','It is printed on the sheet. Please include the fragments.']};
  form.addEventListener('submit',e=>{e.preventDefault();if(!msg.value.trim()){err.textContent='Describe what the material must withstand.';msg.setAttribute('aria-invalid','true');msg.focus();return}
    err.textContent='';msg.removeAttribute('aria-invalid');const [a,b]=say[$('#e-topic').value];$('h3',r).textContent=a;$('p',r).textContent=b;form.hidden=true;r.hidden=false;msg.value='';r.focus()});
  $('#e-again').addEventListener('click',()=>{r.hidden=true;form.hidden=false;msg.focus()})}
})();
