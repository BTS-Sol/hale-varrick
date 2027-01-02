/* The film: opens over the page and plays with sound after a click. At its end the last picture, the whole bar, dissolves slowly
   into the first picture of the page, whose Triad has waited open underneath and closes now ('hv-film' tells it when).
   Nothing is loaded before the click and nothing is remembered afterwards. */
(() => {
const $=q=>document.querySelector(q),box=$('#film'),open=$('#film-open');
if(!box||!open||!box.showModal)return;
const v=$('#film video'),cap=$('#film .cap'),bar=$('#film .bar'),play=$('#film-play'),seek=$('#film-seek'),time=$('#film time'),sub=$('#film-sub'),mute=$('#film-mute'),skip=$('#film-skip'),say=$('#front-say'),under=on=>document.dispatchEvent(new CustomEvent('hv-film',{detail:on})),
  small=Math.min(innerWidth,innerHeight)<=600||(navigator.connection||{}).saveData,BREAK=+box.dataset.break;
let words=true,line=null,idle=0,far=0,closing=false,drag=false;
const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const write=()=>{const t=line&&!line.id.startsWith('seen')?line.text.replace(/&amp;/g,'&'):'';cap.textContent=words?t:'';cap.classList.toggle('on',words&&!!t)};
const wake=()=>{box.classList.add('awake');clearTimeout(idle);idle=setTimeout(()=>{if(!v.paused&&!bar.matches(':focus-within:has(:focus-visible)')&&!drag)box.classList.remove('awake')},2600)};
const state=()=>{play.textContent=v.paused?'Play':'Pause';if(v.paused){clearTimeout(idle);box.classList.add('awake')}else wake()};
const start=()=>v.play().catch(()=>{if(v.error)fail();else state()});
const fail=()=>{cap.textContent='The film has failed. We did say.';cap.classList.add('on');box.classList.add('awake')};
const toggle=()=>{if(v.ended)v.currentTime=0;v.paused?start():v.pause()};
const show=()=>{
  if(box.open)return;closing=false;far=0;box.classList.remove('out','slow');setTimeout(()=>{if(box.open&&!closing)under(true)},500);
  if(!v.currentSrc&&!v.src){v.src=box.dataset.src.replace('.mp4',small?'-720.mp4':'.mp4');const t=document.createElement('track');t.kind='captions';t.srclang='en';t.label='English';t.src=box.dataset.captions;v.append(t);t.track.mode='hidden';
    t.track.addEventListener('cuechange',()=>{line=t.track.activeCues[0]||null;write()})}
  document.documentElement.classList.add('film-on');box.showModal();skip.focus({preventScroll:true});v.currentTime=0;seek.value=0;start();wake()};
const hide=done=>{
  if(closing||!box.open)return;closing=true;const t=far;v.pause();document.documentElement.classList.remove('film-on');scrollTo({top:0,behavior:'instant'});box.classList.toggle('slow',!!done);box.classList.add('out');say.textContent='';under(false);
  setTimeout(()=>{box.close();box.classList.remove('out','slow');line=null;write();open.focus({preventScroll:true});say.textContent=done?'That was one bar. We have more.':t<BREAK?'You left before it broke. It broke anyway.':'You have seen the relevant part.'},matchMedia('(prefers-reduced-motion: reduce)').matches?0:done?1750:600)};
open.addEventListener('click',show);skip.addEventListener('click',()=>hide(false));play.addEventListener('click',toggle);v.addEventListener('click',toggle);
box.addEventListener('cancel',e=>{e.preventDefault();hide(false)});
sub.addEventListener('click',()=>{words=!words;sub.setAttribute('aria-pressed',words);write()});
mute.addEventListener('click',()=>{v.muted=!v.muted;mute.setAttribute('aria-pressed',!v.muted)});
v.addEventListener('play',state);v.addEventListener('pause',state);v.addEventListener('error',fail);v.addEventListener('ended',()=>hide(true));
v.addEventListener('timeupdate',()=>{const d=v.duration||1,t=v.currentTime;far=Math.max(far,t);if(!drag)seek.value=t/d*1000;seek.style.setProperty('--at',seek.value/10+'%');seek.setAttribute('aria-valuetext',clock(t)+' of '+clock(d));time.textContent=clock(t)+' / '+clock(d)});
seek.addEventListener('input',()=>{drag=true;if(v.duration)v.currentTime=seek.value/1000*v.duration;seek.style.setProperty('--at',seek.value/10+'%')});seek.addEventListener('change',()=>{drag=false;wake()});
['pointermove','pointerdown','keydown','focusin'].forEach(n=>box.addEventListener(n,wake));
box.addEventListener('wheel',e=>e.preventDefault(),{passive:false});
box.addEventListener('keydown',e=>{if(e.target===seek||e.ctrlKey||e.metaKey||e.altKey)return;if(e.key===' '&&e.target.tagName!=='BUTTON'||e.key==='k'){e.preventDefault();toggle()}else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();v.currentTime=Math.max(0,v.currentTime+(e.key==='ArrowRight'?5:-5))}else if(e.key==='m')mute.click();else if(e.key==='c')sub.click()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&box.open)v.pause()});
if(location.hash==='#film')show();
})();
