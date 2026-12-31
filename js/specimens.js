/* Sixteen specimens. Each one is drawn on a 400 by 300 field.
   s.p     load, 0 to 1          s.out   true once the limit has been reached
   s.o     seconds since then    s.t     running clock (0 with reduced motion)
   s.a     free running angle    s.hold  true while load is applied            */
(() => {
const INK='#101418', GRAPH='#4a555e', MID='#9fadb5', SOFT='#c3ced4', PALE='#eef2f4', HOT='#d9480f', COLD='#2f5d8c';
const TAU=Math.PI*2, {sin,cos,min,max,abs,PI,sqrt}=Math;
const clamp=(v,a=0,b=1)=>max(a,min(b,v)), mix=(a,b,k)=>a+(b-a)*k, ease=k=>k*k*(3-2*k), step=(a,b,v)=>ease(clamp((v-a)/(b-a)));
const rnd=i=>{const v=sin(i*127.1+311.7)*43758.5453;return v-Math.floor(v)};
const rgb=(a,b,k)=>`rgb(${a.map((v,i)=>Math.round(mix(v,b[i],clamp(k)))).join()})`;
const ramp=(stops,k)=>{k=clamp(k)*(stops.length-1);const i=min(stops.length-2,Math.floor(k));return rgb(stops[i],stops[i+1],k-i)};
const GLOW=[[122,136,145],[96,60,56],[168,44,22],[226,92,20],[250,178,58],[255,242,205]];
const HEAT=[[195,206,212],[214,170,140],[222,110,52],[217,72,15]];
const box=(c,x,y,w,h,f)=>{c.fillStyle=f;c.fillRect(x,y,w,h)};
const dot=(c,x,y,r,f)=>{c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,TAU);c.fill()};
const line=(c,pts,col,w=2)=>{c.strokeStyle=col;c.lineWidth=w;c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.stroke()};
const poly=(c,pts,f)=>{c.fillStyle=f;c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill()};
const ground=(c,y)=>box(c,30,y,340,3,INK);

window.HV_SPECIMENS={

"hv-101":{verb:'Strike the panel',dur:2.6,elastic:.12,read:['Energy absorbed',0,85,' kJ/kg',0],
  back:'Recovered. You will have to mean it.',keep:'It holds, and it will remember.',end:'Spent, as announced. The egg behind it is fine.',again:'Fit a new panel',
  draw(c,s){const d=66*s.p,b=x=>d*Math.exp(-(((x-200)/74)**2)),top=x=>92+b(x),bot=x=>186+b(x)*.06;
    const hy=top(200)-(s.p>0?0:30);
    box(c,150,hy-58,100,56,INK);box(c,190,0,20,max(0,hy-58),GRAPH);
    for(let r=0;r<5;r++)for(let i=0;i<19;i++){const x=48+i*17+(r%2?8:0);if(x>354)continue;const f=(r+.5)/5,h=(bot(x)-top(x)-10)/5,y=mix(top(x)+5,bot(x)-5,f);
      const k=1-h/16.8;c.strokeStyle=k>.25?INK:GRAPH;c.lineWidth=1.6;c.beginPath();c.ellipse(x,y,8,max(1.2,h/2-.6),rnd(i+r*20)*k*1.2,0,TAU);c.stroke()}
    for(const f of[top,bot]){c.strokeStyle=INK;c.lineWidth=7;c.beginPath();for(let x=38;x<=362;x+=6)x>38?c.lineTo(x,f(x)):c.moveTo(x,f(x));c.stroke()}
    c.fillStyle='#fff';c.strokeStyle=INK;c.lineWidth=2.5;c.beginPath();c.ellipse(200,235,18,25,0,0,TAU);c.fill();c.stroke();
    ground(c,261)}},

"hv-102":{verb:'Run the saw',dur:3.6,elastic:.1,spin:s=>s.out?0:(s.hold?1-.75*s.p*s.p:.12)*15,read:['Thread drawn in',0,4.2,' km',1],
  back:'The blade found nothing to hold on to.',keep:'The threads are already in. They will wait.',end:'The drive has stopped. So has the fibre.',again:'Lay new fibre',
  draw(c,s){const cx=262,cy=146,R=78,n=26;
    c.save();c.translate(cx,cy);c.rotate(s.a);c.fillStyle=INK;c.beginPath();for(let i=0;i<n;i++){const a=i/n*TAU;c.lineTo(cos(a)*R,sin(a)*R);c.lineTo(cos(a+.17)*(R-11),sin(a+.17)*(R-11))}c.closePath();c.fill();
    dot(c,0,0,48,GRAPH);dot(c,0,0,9,PALE);for(let i=0;i<4;i++)dot(c,cos(i*TAU/4)*30,sin(i*TAU/4)*30,5,PALE);c.restore();
    for(let i=0;i<13;i++){const y=48+i*16;line(c,[[30,y],[118,y]],COLD,5)}
    const m=Math.floor(3+s.p*30);if(s.p>0)for(let i=0;i<m;i++){const y=48+(i%13)*16,a=PI+.9-(i%13)*.15,r=R-20+rnd(i)*24*s.p,w=s.out?0:sin(s.t*9+i)*5*(s.hold?1:.2);
      c.strokeStyle=COLD;c.globalAlpha=.75;c.lineWidth=1.3;c.beginPath();c.moveTo(118,y);c.bezierCurveTo(150,y+w,cx+cos(a)*r-34,cy+sin(a)*r+w,cx+cos(a)*r,cy+sin(a)*r);c.stroke()}
    c.globalAlpha=1;const rings=Math.floor(s.p*34);for(let i=0;i<rings;i++){c.strokeStyle=COLD;c.lineWidth=1.8;c.globalAlpha=.8;const r=30+rnd(i+7)*(24+34*s.p),e=.86+rnd(i+40)*.14;c.beginPath();c.ellipse(cx,cy,r,r*e,rnd(i)*PI+s.a*.98,rnd(i+3)*2,rnd(i+3)*2+4.6);c.stroke()}
    c.globalAlpha=1;ground(c,261);box(c,cx-7,cy+R+4,14,261-cy-R-4,INK)}},

"hv-103":{verb:'Pull and chill',dur:3.6,elastic:.3,read:['Temperature',45,-10,' °C',0],
  back:'It let go politely.',keep:'Still holding on. It does that.',end:'Too cold. It snapped, exactly where the sheet said.',again:'Spread a new layer',
  draw(c,s){const g=22+150*s.p,l=200-g/2,r=200+g/2,o=s.out?s.o:0,q=s.out?min(o*60,34):0;
    box(c,l-62-q,62,62,176,INK);box(c,r+q,62,62,176,INK);box(c,0,142,l-62-q,14,GRAPH);box(c,r+62+q,142,400,14,GRAPH);
    const col=rgb([186,140,60],[150,186,204],s.p);
    for(let i=0;i<17;i++){const y=72+i*9.8,y2=y+(rnd(i)-.5)*46*s.p,w=mix(11,2.2+rnd(i+5)*3,s.p),sag=(1-s.p)*4+s.p*3*sin(s.t*2+i)*(s.out?0:1);
      if(!s.out){c.strokeStyle=col;c.lineCap='round';c.lineWidth=w;c.beginPath();c.moveTo(l,y);c.quadraticCurveTo(200,(y+y2)/2+sag,r,y2);c.stroke();
        poly(c,[[l,y-7],[l+16*s.p+3,y],[l,y+7]],col);poly(c,[[r,y2-7],[r-16*s.p-3,y2],[r,y2+7]],col)}
      else{const cut=.25+rnd(i+9)*.5;line(c,[[l-q,y],[l-q+g*cut*.7,mix(y,y2,cut*.7)]],col,w);line(c,[[r+q,y2],[r+q-g*(1-cut)*.7,mix(y2,y,(1-cut)*.7)]],col,w);
        const fy=min(256,mix(y,y2,cut)+180*o*o+20*o);c.save();c.translate(mix(l,r,cut)+(rnd(i+2)-.5)*40*min(1,o),fy);c.rotate(rnd(i)*6+min(o,1)*3);box(c,-7,-1.5,14,3,col);c.restore()}}
    c.lineCap='butt';ground(c,261)}},

"hv-104":{verb:'Load the edge',dur:3,elastic:.9,read:['Edge load',0,100,' % of limit',0],
  back:'Not a mark on it.',keep:'It holds. Do not touch the edge.',end:'It chipped at the edge. It was hard, not flexible.',again:'Mount a new block',
  draw(c,s){const o=s.out?s.o:0,y0=118;
    box(c,70,214,230,47,SOFT);for(let i=0;i<9;i++)line(c,[[78+i*26,261],[92+i*26,214]],MID,1.5);
    const body=[[62,y0],[262,y0],[250,152],[268,176],[262,214],[62,214]],chip=[[262,y0],[322,y0],[322,214],[262,214],[268,176],[250,152]];
    const grains=(clip,dx)=>{c.save();c.beginPath();clip.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.clip();c.strokeStyle='#5f6d77';c.lineWidth=1;
      for(let i=0;i<15;i++)for(let j=0;j<6;j++){const p=(a,b)=>[60+a*19+(rnd(a*9+b*31)-.5)*13,y0-4+b*20+(rnd(a*17+b*5)-.5)*13];c.beginPath();c.moveTo(...p(i,j));c.lineTo(...p(i+1,j));c.lineTo(...p(i,j+1));c.stroke()}c.restore()};
    poly(c,body,INK);grains(body);
    c.save();if(s.out){const f=min(261-214,190*o*o);c.translate(292+min(36,o*90),166+f);c.rotate(min(.42,o*1.3));c.translate(-292,-166)}poly(c,chip,INK);grains(chip);c.restore();
    if(s.p>.9&&!s.out)line(c,[[262,y0],[256,134],[250,152]],HOT,2.5);
    const hy=y0-(s.p>0?0:16)+(s.out?min(20,o*200):0);poly(c,[[284,hy],[266,hy-34],[302,hy-34]],GRAPH);box(c,266,hy-74,36,40,GRAPH);box(c,276,0,16,max(0,hy-74),MID);
    ground(c,261)}},

"hv-105":{verb:'Send the signal',dur:4.4,elastic:1,read:['Nature of the signal',null],
  back:'Signal withdrawn. It is a fabric again.',keep:'',end:'Power exhausted. It is a fabric again.',again:'Restore the power',
  draw(c,s){const k=s.out?1-step(0,.5,s.o):step(0,.08,s.p),n=30,L=192,pts=[];let x=72,y=112,a;
    for(let i=0;i<=n;i++){pts.push([x,y]);const f=i/n;a=(1-k)*(1.5*sqrt(f)*1.02+.1*sin(f*9+s.t*2.2)*f);x+=cos(a)*L/n;y+=sin(a)*L/n}
    box(c,30,60,42,201,INK);box(c,58,92,30,11,GRAPH);box(c,58,121,30,11,GRAPH);
    c.lineJoin='round';line(c,pts,COLD,12);line(c,pts,k>.6?PALE:'#7f9dbb',1.5);c.lineJoin='miter';
    if(k>.02||s.out){const o=s.out?s.o:0,wy=s.out?min(261-44,68+300*o*o):mix(217,68,k),wx=mix(290,240,k)-22;box(c,wx,wy-.5,44,44-(k>.9?6:0),INK);c.fillStyle=PALE;c.fillRect(wx+17,wy+15,10,10)}else{box(c,278,217,44,44,INK);box(c,295,232,10,10,PALE)}
    if(k>.5&&!s.out)for(let i=0;i<3;i++){c.strokeStyle=INK;c.globalAlpha=.25+.5*abs(sin(s.t*5-i));c.lineWidth=2.5;c.beginPath();c.arc(51,40,9+i*8,-2.4,-.74);c.stroke()}c.globalAlpha=1;ground(c,261)}},

"hv-106":{verb:'Strike faster',dur:3.8,elastic:.97,read:['Impact speed',0,100,' % of limit',0],
  back:'Fluid again. It bears no grudge.',keep:'Still solid.',end:'Past the point. It has stopped getting harder, and the ball has not.',again:'Settle the fluid',
  draw(c,s){const h=step(.2,.5,s.p),ph=s.t?(s.t*(.55+s.p*.9))%1:.62,deep=s.out?92:mix(80,3,h),Y=132;
    let y;if(s.out)y=min(Y+92,40+520*s.o*s.o);else if(!s.p)y=Y+72+3*sin(s.t*1.4);else{const f=ph<.4?(ph/.4)**2:1,u=ph<.4?0:(ph-.4)/.6;y=ph<.4?mix(24,Y-17,f):h>.6?Y-17+deep*sin(min(1,u*5)*PI/2)*(1)-(u>.25?90*ease(clamp((u-.25)/.75)):0):Y-17+deep*sin(u*PI)}
    c.fillStyle='#d9e2e6';c.fillRect(54,Y,292,122);
    const near=!s.out&&s.p>0&&ph>.38&&ph<.62?h:0;
    for(let i=0;i<230;i++){const px=60+rnd(i)*280,py=Y+6+rnd(i+300)*110,dx=px-200,dy=py-y,d=sqrt(dx*dx+dy*dy),j=clamp(1-d/95)*near,jx=s.t?sin(s.t*.7+i)*2*(1-h):0;let qx=px+jx-dx*.24*j,qy=py-(py-Y-26)*.2*j;if(d<19&&!near){qx=200+dx/d*20;qy=y+dy/d*20;if(qy<Y)continue}dot(c,qx,qy,2.7+j*1.7,j>.12?INK:MID)}
    dot(c,200,y,17,s.out?HOT:INK);box(c,48,Y-34,6,162,INK);box(c,346,Y-34,6,162,INK);box(c,48,254,304,7,INK);ground(c,261)}},

"hv-201":{verb:'Heat it',dur:4.6,elastic:.62,read:['Temperature',20,3900,' °C',0],
  back:'Cooled, slowly. Slowly is important.',keep:'It holds its shape. It will not hold its surface.',end:'Melted, at the temperature on the sheet. Most metals left hours ago.',again:'Cast a new nose',
  draw(c,s){const k=s.p,o=s.out?min(1,s.o/1.6):0,col=ramp(GLOW,s.out?.84:k*.95);
    const f=clamp(k*1.6);if(k>.02)for(let i=0;i<26;i++){const y=58+i*7.4,v=((s.t*(1.4+rnd(i))+rnd(i+4))%1),x=20+v*110,d=abs(y-150)/92;c.strokeStyle=ramp([[210,190,176],[226,110,30],[250,190,80]],k);c.globalAlpha=f*(1-v*.5)*.9;c.lineWidth=3;c.beginPath();c.moveTo(x,y);c.lineTo(x+22+k*22,y+(y-150)*.12*v*(1+d));c.stroke()}c.globalAlpha=1;
    c.save();if(k>.35){c.shadowColor=col;c.shadowBlur=46*(k-.3)}c.fillStyle=col;c.beginPath();c.moveTo(300,72);c.bezierCurveTo(200+30*o,74+40*o,132+40*o,104+48*o,132+44*o,150+34*o);c.bezierCurveTo(132+10*o,196+30*o,200,228+20*o,300,228+18*o);
    c.closePath();c.fill();c.restore();
    if(s.out)for(let i=0;i<6;i++){const x=170+i*22,l=min(255-(224+4*rnd(i)),s.o*(26+rnd(i)*40));box(c,x,214,7+rnd(i)*5,l+10,col);dot(c,x+4+rnd(i)*2,224+l,6+rnd(i)*3,col)}
    box(c,300,60,34,180,INK);box(c,334,130,66,40,GRAPH);ground(c,261)}},

"hv-202":{verb:'Add heat',dur:4,elastic:1,read:['Heat sink filled',0,100,' %',0],
  back:'Carried off. No thanks were necessary.',keep:'',end:'The sink is full. Heat has nowhere left to go.',again:'Empty the sink',
  draw(c,s){const k=s.p,sp=clamp(k*3);
    for(let i=0;i<13;i++){const x=48+i*24,h=112,far=abs(i-6)/6,f=clamp((k*1.5-far*.4)/1.1);box(c,x,42,13,h,SOFT);const g=c.createLinearGradient(0,154,0,154-h);g.addColorStop(0,ramp(HEAT,f*1.05));g.addColorStop(clamp(f+.02),ramp(HEAT,f*.9));g.addColorStop(clamp(f+.16),'#c3ced4');box(c,x,42,13,h,g)}
    const g=c.createLinearGradient(40,0,360,0);for(let i=0;i<=10;i++){const u=i/10,d=abs(u-.5)*2;g.addColorStop(u,ramp(HEAT,clamp(k*1.5+.25*sp-d*(1-sp)*1.2)))}
    box(c,40,154,320,16,g);c.strokeStyle=INK;c.lineWidth=3;c.strokeRect(40,154,320,16);
    box(c,164,176,72,34,INK);for(let i=0;i<5;i++){box(c,172+i*13,210,5,12,GRAPH)}dot(c,200,193,8,ramp(HEAT,k>0?.5+k*.5:0));
    if(k>0&&!s.out)for(let i=0;i<14;i++){const v=(s.t*.9+i/14)%1,dir=i%2?1:-1;dot(c,200+dir*v*150,162,3,PALE)}
    box(c,130,222,140,39,GRAPH);ground(c,261)}},

"hv-203":{verb:'Bring in the clouds',dur:3.8,elastic:1,read:['Cooling',100,0,' W/m²',0],
  back:'The sky is clear. So is the invoice.',keep:'',end:'Overcast. The largest cold reservoir in existence is temporarily closed.',again:'Clear the sky',
  draw(c,s){const k=s.p;
    poly(c,[[70,206],[200,160],[330,206],[330,216],[200,170],[70,216]],'#fff');line(c,[[70,216],[70,206],[200,160],[330,206],[330,216]],INK,3);poly(c,[[92,213],[200,175],[308,213],[308,261],[92,261]],GRAPH);box(c,184,226,32,35,PALE);
    for(let i=0;i<11;i++){const x=86+i*22.8,y0=206-(1-abs(x-200)/130)*46-6,v=(s.t*.5+rnd(i))%1,block=(i+1)/12<k*1.05,topY=block?92:14;
      for(let j=0;j<4;j++){const f=(v+j/4)%1,y=mix(y0,topY,f);c.strokeStyle=COLD;c.globalAlpha=(block?(1-f)*.7:1-f*.55);c.lineWidth=2.4;c.beginPath();for(let q=0;q<=8;q++){const yy=y-q*2.3;if(yy<topY)break;q?c.lineTo(x+sin(q*1.5+i)*3,yy):c.moveTo(x+sin(i)*3,yy)}c.stroke()}}c.globalAlpha=1;
    const cl=(x,y,z)=>{c.fillStyle='#b7c3c9';[[0,0,24],[26,-10,28],[56,-4,25],[80,4,18],[-22,6,17]].forEach(([a,b,r])=>{c.beginPath();c.arc(x+a*z,y+b*z,r*z,0,TAU);c.fill()});c.fillRect(x-24*z,y+2*z,108*z,20*z)};
    const m=ease(k);cl(mix(-150,54,m),72,1.05);cl(mix(-300,140,m),52,1);cl(mix(-420,226,m),70,1.1);cl(mix(-560,300,m),50,.9);ground(c,261)}},

"hv-204":{verb:'Hold the beam',dur:4.4,elastic:.55,read:['Exposure at 100 kW/cm²',0,30,' s',1],
  back:'Returned to sender.',keep:'The mirror holds. The fingerprint is warm.',end:'The fingerprint absorbed, grew hot, and the beam did the rest.',again:'Polish a new plate',
  draw(c,s){const on=s.hold||s.out&&s.o<1.1,hx=236,hy=150,k=s.p;
    c.save();c.translate(hx,hy);for(let i=0;i<9;i++)box(c,i*5,-104,3.2,208,i%2?'#8fa3af':INK);box(c,47,-104,22,208,GRAPH);
    c.strokeStyle='#7c8b95';c.lineWidth=1.2;for(let i=0;i<5;i++){c.beginPath();c.ellipse(-1,0,1.5+i*.9,6+i*4.4,0,PI*.5,PI*1.5);c.stroke()}
    if(k>.3){const g=(k-.3)/.7;c.fillStyle=ramp(GLOW,.35+g*.6);c.globalAlpha=clamp(g*1.4);c.beginPath();c.ellipse(4,0,4+9*g,6+15*g,0,0,TAU);c.fill();c.globalAlpha=1}
    if(s.out){const q=min(1,s.o*3);c.fillStyle='#dfe7ea';c.beginPath();c.moveTo(-3,-17*q);for(let i=0;i<=8;i++)c.lineTo(i*9,-(15+rnd(i)*7)*q);for(let i=8;i>=0;i--)c.lineTo(i*9,(15+rnd(i+20)*7)*q);c.closePath();c.fill();c.strokeStyle=HOT;c.lineWidth=2.5;c.stroke()}
    c.restore();
    if(on){const w=6+1.2*sin(s.t*40),b=(p,a)=>{line(c,p,'#9fc0e2',w+7*a);line(c,p,COLD,w);line(c,p,'#fff',w*.35)};b([[-10,46],[hx-2,hy]],1);if(s.out)b([[hx-2,hy],[410,223]],1);else b([[hx-2,hy],[-10,254]],1)}
    box(c,hx+18,254,44,7,INK);ground(c,261);poly(c,[[0,30],[34,40],[28,66],[0,58]],INK)}},

"hv-301":{verb:'Let it warm',dur:4.6,elastic:.985,read:['Temperature',-65,-38,' °C',0],
  back:'Cold again. It resumes as if nothing had happened.',keep:'It may still recover. Be quick.',end:'Lost for good. It is now a rather ordinary ceramic.',again:'Commission another',
  draw(c,s){const lift=s.out?0:1-step(.46,.72,s.p),y=196-lift*66+(s.t?sin(s.t*1.8)*3*lift:0),tilt=(1-lift)*.05;
    for(let i=0;i<16;i++){const v=(s.t*.16+rnd(i))%1,x=70+rnd(i+30)*260;c.globalAlpha=(1-s.p*1.25)*.5*sin(v*PI);if(c.globalAlpha>.01&&s.p<.8)dot(c,x+sin(s.t+i)*10,214-v*20+(x<100||x>300?v*42:0),16+v*18,'#c9dbe6')}c.globalAlpha=1;
    if(lift>.03){c.strokeStyle=COLD;c.lineWidth=1.8;for(let i=0;i<5;i++){c.globalAlpha=lift*(.8-i*.12);for(const d of[-1,1]){c.beginPath();c.moveTo(200+d*14,y+18);c.bezierCurveTo(200+d*(26+i*20),y+30+lift*20,200+d*(74+i*22),y+24+lift*18,200+d*(66+i*22),y-18-i*5);c.stroke()}}c.globalAlpha=1}
    c.save();c.translate(200,y);c.rotate(tilt);box(c,-44,-20,88,38,INK);box(c,-44,-20,44,38,GRAPH);c.fillStyle=PALE;c.font='600 20px "Plex Condensed",sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText('N',-22,0);c.fillText('S',22,0);c.restore();
    const col=rgb([47,93,140],[138,132,124],step(.4,1,s.p));box(c,92,214,216,24,col);box(c,92,214,216,4,s.p<.5?'#dbe9f2':'#a8a29a');if(s.out)line(c,[[150,214],[158,224],[152,230],[162,238]],INK,1.8);
    box(c,70,238,260,23,INK);ground(c,261)}},

"hv-302":{verb:'Open the shutter',dur:4.6,elastic:.08,read:['Converter life used',0,100,' %',0],
  back:'Barely noticed.',keep:'It keeps its share. It also keeps count.',end:'The converter has aged out. The layers still hold, the light does not.',again:'Fit a new converter',
  draw(c,s){const X=[150,186,222,236],on=s.hold;
    box(c,150,44,36,196,'#dbe4e8');for(let i=0;i<40;i++)dot(c,156+rnd(i)*24,50+rnd(i+60)*184,1.6,MID);box(c,186,44,36,196,'#3a3f38');box(c,222,44,12,196,s.out?MID:rgb([240,190,80],[159,173,181],s.p));box(c,234,44,34,196,INK);c.strokeStyle=INK;c.lineWidth=3;c.strokeRect(150,44,118,196);
    box(c,24,70,40,144,INK);box(c,64,on?70:112,8,on?18:60,GRAPH);if(on)box(c,64,196,8,18,GRAPH);
    if(on)for(let i=0;i<46;i++){const g=i%2,v=(s.t*(.8+rnd(i)*.5)+rnd(i+11))%1,pass=rnd(i+77)<(g?.25:.05),stop=pass?400:g?238+rnd(i)*24:154+rnd(i+5)*50,x=72+v*340,y=84+rnd(i+22)*116;if(x>stop){if(x<stop+22){c.globalAlpha=1-(x-stop)/22;dot(c,stop,y,4.5,g?'#f0be50':COLD);c.globalAlpha=1}continue}
      if(g){c.strokeStyle='#c98a14';c.lineWidth=1.8;c.beginPath();for(let q=0;q<9;q++)c.lineTo(x-q*2.4,y+sin(q*1.3)*3.4);c.stroke()}else dot(c,x,y,3,COLD)}
    line(c,[[228,240],[228,250],[312,250],[312,214]],INK,2.5);const lit=on&&!s.out?1-s.p*.8:0;if(lit){c.globalAlpha=.35*lit;dot(c,312,196,34,'#f6d27a');c.globalAlpha=1}dot(c,312,196,15,lit?rgb([195,206,212],[250,205,90],lit):SOFT);c.strokeStyle=INK;c.lineWidth=2.5;c.beginPath();c.arc(312,196,15,0,TAU);c.stroke();box(c,305,210,14,9,INK);ground(c,261)}},

"hv-303":{verb:'Charge and discharge',dur:5,elastic:0,read:['Cycles',0,700,'',0],
  back:'',keep:'It carries on. It carries, on the whole, everything.',end:'700 cycles. 80 percent remains, and the weight has not moved.',again:'Install a new beam',
  draw(c,s){const cap=1-.2*s.p,f=s.hold?abs((s.p*22)%2-1):s.out?1:1,lv=cap*f,sag=3+4*s.p,y=x=>132+sag*(1-((x-200)/150)**2);
    box(c,50,146,30,115,INK);box(c,320,146,30,115,INK);
    [[104,62,54],[164,84,72],[242,54,56]].forEach(([x,h,w])=>{box(c,x,y(x+w/2)-h+1,w,h,GRAPH);box(c,x+w/2-9,y(x+w/2)-h-7,18,8,GRAPH)});
    c.fillStyle='#fff';c.beginPath();c.moveTo(42,y(50));c.quadraticCurveTo(200,132+sag*2.1,358,y(350));c.lineTo(358,y(350)+42);c.quadraticCurveTo(200,174+sag*2.1,42,y(50)+42);c.closePath();c.fill();
    c.save();c.clip();const n=16;for(let i=0;i<n;i++){const on=(i+1)/n<=lv+.001,x=49+i*19;box(c,x,y(x)+6,14,30,on?COLD:(i+1)/n>cap+.001?'#e7cfc3':'#d9e2e6')}c.restore();c.strokeStyle=INK;c.lineWidth=4;c.stroke();
    if(s.p>.02){const x=46+304*.8;line(c,[[x,184+sag],[x,206]],s.out?HOT:MID,2.5);c.fillStyle=s.out?'#b63a08':GRAPH;c.font='600 15px "Plex Condensed",sans-serif';c.textAlign='center';c.textBaseline='alphabetic';c.fillText('80 %',x,224)}ground(c,261)}},

"hv-401":{verb:'Open a crack',dur:3.2,elastic:.985,heal:.42,read:['Crack width',0,.4,' mm',2],
  back:'Closed. No one was called.',keep:'It is closing. Give it six hours.',end:'That is no longer a crack. That is a hole.',again:'Pour a new sheet',
  draw(c,s){const o=s.out?min(1,s.o*2):0,g=26*s.p+34*o,z=[[0,62],[9,86],[-7,108],[10,132],[-6,156],[8,180],[-3,200],[0,222]],d=y=>s.out?1:clamp((s.p*1.35*170-(y-62))/60);
    if(s.p<.004&&!s.out)box(c,46,62,308,160,'#a9bccb');const L=z.map(([x,y])=>[200+x-g*.5*d(y),y]),R=z.map(([x,y])=>[200+x+g*.5*d(y),y]),col='#a9bccb';if(s.p<.004&&!s.out){c.strokeStyle=INK;c.lineWidth=3;c.strokeRect(46,62,308,160)}else{
    c.save();c.translate(-10*o,0);poly(c,[[46,62],...L,[46,222]],col);line(c,[[200+L[0][0]-200,62],[46,62],[46,222],[L.at(-1)[0],222]],INK,3);c.restore();c.save();c.translate(10*o,0);poly(c,[[354,62],...R,[354,222]],col);line(c,[[R[0][0],62],[354,62],[354,222],[R.at(-1)[0],222]],INK,3);c.restore()}
    if(s.p>.01){c.save();c.translate(-10*o,0);line(c,L.filter(([,y])=>d(y)>0),s.out?HOT:INK,2.5);c.restore();c.save();c.translate(10*o,0);line(c,R.filter(([,y])=>d(y)>0),s.out?HOT:INK,2.5);c.restore()}
    if(!s.out&&s.p>.03)z.slice(1,-1).forEach(([x,y],i)=>{if(d(y)<.05)return;for(let q=0;q<2;q++){const yy=y+q*11-4,w=g*.5*d(y),r=s.hold?.42:.42+.58*abs(sin(s.t*3+i+q));line(c,[[200+x-w,yy],[200+x-w+w*r,yy]],COLD,1.6);line(c,[[200+x+w,yy],[200+x+w-w*r,yy]],COLD,1.6)}});
    box(c,24,54,22,176,INK);box(c,354,54,22,176,INK);line(c,[[24,240],[24,261]],INK,3);line(c,[[376,240],[376,261]],INK,3);ground(c,261)}},

"hv-402":{verb:'Raise the frequency',dur:5,elastic:1,read:['Frequency',60,2000,' Hz',0],
  back:'Switched off. The floor had no comment.',keep:'',end:'Outside its band. The floor has now been informed.',again:'Return to the band',
  draw(c,s){const amp=s.out?1:s.p<.3?1-step(.12,.3,s.p):step(.72,.95,s.p),run=s.hold||s.out&&s.o<1.6,fr=26+s.p*40,j=run?sin(s.t*fr)*3.2:0,fl=run?amp:0;
    const X=j;box(c,132+X,58+j*.6,136,72,INK);dot(c,176+X,94+j*.6,22,GRAPH);c.save();c.translate(176+X,94+j*.6);c.rotate(s.a);box(c,-18,-3,36,6,PALE);box(c,-3,-18,6,36,PALE);c.restore();box(c,214+X,76+j*.6,38,8,GRAPH);box(c,214+X,92+j*.6,38,8,GRAPH);box(c,214+X,108+j*.6,38,8,GRAPH);
    const top=132+j*.6,bot=206;for(let r=0;r<4;r++)for(let i=0;i<8;i++){const f=r/4,h=(bot-top)/4,x=124+i*19+j*(1-f)*(1-fl),y=top+r*h,sw=run&&!fl?-j*1.6:0;c.strokeStyle=GRAPH;c.lineWidth=2;c.beginPath();c.moveTo(x,y);c.lineTo(x+19,y+h);c.moveTo(x+19,y);c.lineTo(x,y+h);c.stroke();dot(c,x+9.5+sw*(1-f),y+h/2,4,COLD)}
    box(c,118,204,164,6,INK);
    c.fillStyle=GRAPH;c.beginPath();c.moveTo(20,214);for(let x=20;x<=380;x+=5)c.lineTo(x,212+fl*5*sin(x*.13-s.t*24));c.lineTo(380,261);c.lineTo(20,261);c.closePath();c.fill();
    const gy=212+fl*5*sin(330*.13-s.t*24);c.fillStyle='#cfdde6';c.beginPath();c.moveTo(316,gy-24);for(let x=316;x<=346;x+=3)c.lineTo(x,gy-24+fl*3.4*sin(x*.7+s.t*30));c.lineTo(344,gy);c.lineTo(318,gy);c.closePath();c.fill();line(c,[[313,gy-38],[318,gy],[344,gy],[349,gy-38]],INK,2.5);ground(c,261)},spin:s=>s.hold||s.out&&s.o<1.6?18:0},

"hv-403":{verb:'Write',dur:5.5,elastic:0,read:['Written',0,300,' TB',0],
  back:'',keep:'What is written stays written.',end:'Plate full, day 87. It cannot be changed, only regretted.',again:'Start another plate',
  draw(c,s){const cx=200,cy=146,R=106,N=620,n=Math.floor(N*s.p);dot(c,cx,cy,R,'#fbfdfe');c.strokeStyle=INK;c.lineWidth=3;c.beginPath();c.arc(cx,cy,R,0,TAU);c.stroke();c.strokeStyle='#d3dee4';c.lineWidth=5;c.beginPath();c.arc(cx,cy,R-6,-2.5,-1.2);c.stroke();
    let hx=cx,hy=cy;for(let i=0;i<=n&&i<N;i++){const r=sqrt((i+4)/(N+4))*(R-14),a=i*2.39996,x=cx+cos(a)*r,y=cy+sin(a)*r;hx=x;hy=y;box(c,x-1.7,y-1.7,3.4,3.4+rnd(i)*3,rnd(i+9)>.82?COLD:INK)}
    if(s.hold&&!s.out){line(c,[[cx,0],[hx,hy]],COLD,1.6);dot(c,hx,hy,4.5,COLD)}box(c,cx-13,0,26,18,INK);box(c,cx-34,250,68,11,GRAPH);ground(c,261)}}
};
})();
