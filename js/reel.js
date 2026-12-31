/* Rendered sequences. One .hvp file per scene: "HVP1", number of frames, number of load frames,
   the size of every frame, then the WebP frames one after another. Frames become available while the file is still loading. */
(() => {
const {min,max,abs}=Math,open=[];
window.HVReel=class{
  constructor(canvas,src,keep=22){Object.assign(this,{cv:canvas,src,keep,n:0,load:0,got:0,at:-1,dead:false,bits:new Map(),busy:new Set(),off:[],data:null})}
  start(){
    const i=open.indexOf(this);if(i>=0)open.splice(i,1);open.push(this);
    while(open.length>5)open.shift().drop(true);            /* only the last few scenes stay in memory */
    return this.job||(this.job=this.pull().catch(()=>{this.dead=!this.got;this.job=this.dead?this.job:null}))}
  async pull(){
    const mine=this.token={},r=await fetch(this.src);if(!r.ok)throw new Error(r.status);
    const rd=r.body.getReader();let head=new Uint8Array(0),pos=0;
    const feed=c=>{
      if(!this.data){const h=new Uint8Array(head.length+c.length);h.set(head);h.set(c,head.length);head=h;if(h.length<12)return;
        const v=new DataView(h.buffer),n=v.getUint32(4,true),s=12+n*4;if(h.length<s)return;
        const off=[s];for(let i=0;i<n;i++)off.push(off[i]+v.getUint32(12+i*4,true));
        this.off=off;this.data=new Uint8Array(off[n]);this.load=v.getUint32(8,true);this.n=n;c=h}
      this.data.set(c.subarray(0,this.data.length-pos),pos);pos+=c.length;
      while(this.got<this.n&&this.off[this.got+1]<=pos)this.got++};
    for(;;){const {done,value}=await rd.read();if(this.token!==mine)return rd.cancel();if(done)break;feed(value)}
  }
  drop(all){this.bits.forEach(b=>b.close&&b.close());this.bits.clear();if(all){this.token=null;this.data=null;this.got=0;this.job=null}}
  async decode(i){
    if(i<0||i>=this.got||this.bits.has(i)||this.busy.has(i)||this.busy.size>5)return;this.busy.add(i);
    try{const b=new Blob([this.data.subarray(this.off[i],this.off[i+1])],{type:'image/webp'});let m;
      if(window.createImageBitmap)m=await createImageBitmap(b);else{m=new Image;const u=URL.createObjectURL(b);m.src=u;await m.decode();URL.revokeObjectURL(u)}
      if(this.data)this.bits.set(i,m);else m.close&&m.close()}catch{}
    this.busy.delete(i)}
  /* Shows frame i, or the nearest one that is ready, and decodes ahead in the direction of travel. */
  show(i,dir=1){
    if(!this.got)return;i=max(0,min(this.got-1,i));
    for(let k=0;k<9;k++)this.decode(i+k*dir);
    if(this.bits.size>this.keep){const far=[...this.bits.keys()].sort((a,b)=>abs(b-i)-abs(a-i));while(this.bits.size>this.keep){const k=far.shift();const b=this.bits.get(k);b.close&&b.close();this.bits.delete(k)}}
    let best=-1;for(const k of this.bits.keys())if(best<0||abs(k-i)<abs(best-i))best=k;
    if(best<0||this.at>=0&&abs(best-i)>=abs(this.at-i))return;
    const b=this.bits.get(best),w=b.width,h=b.height;if(this.cv.width!==w||this.cv.height!==h){this.cv.width=w;this.cv.height=h}
    this.cv.getContext('2d').drawImage(b,0,0);this.at=best;this.cv.classList.add('up')}
};
})();
