'use strict';
const $=s=>document.querySelector(s), id=s=>$('#'+s);
const icons={
 play:'M6 3L20 12L6 21Z',pause:'M7 5V19M17 5V19',
 cut:'M3 9V20H21V9M2 9H22M3 5V4H7M10 4H14M17 4H21V5M3 15L9 9M6 20L17 9M14 20L21 13',
 list:'M8 5H21M8 12H21M8 19H21M3 5H4M3 12H4M3 19H4',
 reset:'M3 3V9H9 M3.5 9A9 9 0 1 1 3.5 15',
 help:'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12M9 9A3 3 0 1 1 14 11L12 13V14M12 17V17.3',
 search:'M18 10.5A7.5 7.5 0 1 1 3 10.5A7.5 7.5 0 1 1 18 10.5M16 16L21 21',
 orbit:'M17 8L20 11L23 8M20 11C20 -1 4 -1 4 11M20 14C18 23 6 23 4 14M5 8C-5 9 0 17 12 17C24 17 25 12 22 11M12 10V10.1',
 pan:'M12 2V22M2 12H22M8 6L12 2L16 6M8 18L12 22L16 18M6 8L2 12L6 16M18 8L22 12L18 16',
 minus:'M5 12H19',plus:'M5 12H19M12 5V19',
 x:'M5 5L19 19M5 19L19 5',
 eye:'M2 12Q12 -3 22 12Q12 27 2 12ZM15 12A3 3 0 1 1 9 12A3 3 0 1 1 15 12',
 off:'M2 2L22 22M4 9L2 12Q8 21 16 19M9 5Q17 4 22 12L20 15M10 10Q8 16 14 14',
 focus:'M9 4H4V9M15 4H20V9M20 15V20H15M4 15V20H9M9 9H15V15H9Z'
};
const icon=k=>'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[k]+'"/></svg>';
document.querySelectorAll('[data-i]').forEach(e=>{
 e.insertAdjacentHTML('afterbegin',icon(e.dataset.i));
 if(e.title)e.setAttribute('aria-label',e.title);
});
const parts=/*META*/, data='/*DATA*/';
const canvas=$('canvas'), ctx=canvas.getContext('2d');
const small=matchMedia('(max-width:850px)');
const groups=new Map();
const pi=Math.PI;
const presets={start:[.55,.38],mechanism:[.36,1.02],rear:[pi-.55,.38],front:[0,0],back:[pi,0],left:[-pi/2,0],right:[pi/2,0],top:[0,pi/2],bottom:[0,-pi/2]};
/*MOTION*/
let yaw,pitch,scale=1,center=[0,0,0],panX=0,panY=0,moving=false,selection=null,ready=false;
let right,up,depth,frame=0,timer;
let W,H,dpr,zbuf,ids,buffer;
const dot=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2];
function rotate(){
 const a=Math.sin(yaw),b=Math.cos(yaw),c=Math.sin(pitch),d=Math.cos(pitch);
 right=[b,a,0];up=[-a*c,b*c,d];depth=[a*d,-b*d,c];
}
function size(){
 const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
 for(const p of parts)if(p.group.show)for(let k=0;k<3;k++){
   lo[k]=Math.min(lo[k],p.bounds[k]);hi[k]=Math.max(hi[k],p.bounds[k+3]);
 }
 return {lo,hi};
}
function fit(){
 if(!parts.some(p=>p.group.show))return;
 rotate();
 const {lo,hi}=size();
 center=lo.map((x,k)=>(x+hi[k])/2);
 let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity;
 const a=dot(center,right),b=dot(center,up);
 for(const p of parts)if(p.group.show){
   const v=p.v;
   for(let i=0;i<v.length;i+=3){
     const x=v[i]*right[0]+v[i+1]*right[1]+v[i+2]*right[2]-a;
     const y=v[i]*up[0]+v[i+1]*up[1]+v[i+2]*up[2]-b;
     minX=Math.min(minX,x);maxX=Math.max(maxX,x);
     minY=Math.min(minY,y);maxY=Math.max(maxY,y);
   }
 }
 const h=canvas.clientHeight, compact=demoActive&&window.innerHeight<=520;
 const t=compact?12:h<500?52:selection?129:78, btm=compact?12:demoActive?56:h<500?56:111;
 scale=.9*Math.min(canvas.clientWidth/(maxX-minX||1),Math.max(h*.4,h-t-btm)/(maxY-minY||1));
 panX=-(maxX+minX)*scale/2;
 panY=(maxY+minY)*scale/2+(t-btm)/2;
 draw();
}
function zoom(f,x=0,y=0){
 const s=Math.max(.04,Math.min(1e4,scale*f));
 panX=x+(panX-x)*s/scale;panY=y+(panY-y)*s/scale;scale=s;
 draw(true);
}
function draw(fast=false){
 if(!ready)return;
 clearTimeout(timer);
 if(playing)return;
 cancelAnimationFrame(frame);
 frame=requestAnimationFrame(()=>render(fast));
 if(fast)timer=setTimeout(()=>draw(),145);
}
// The CPU z-buffer also records the exact visible part for picking.
// One material lookup per pixel provides studio reflections and diffuse light.
const diffuse=new Float32Array(65536),spec=new Float32Array(65536);
for(let i=0;i<65536;i++){
 const x=((i&255)-127.5)/127.5,y=((i>>8)-127.5)/127.5,z=Math.sqrt(Math.max(0,1-x*x-y*y));
 const ry=2*y*z,rx=2*x*z;
 const strip=Math.exp(-((ry-.45)**2)*28)+.65*Math.exp(-((rx-.8)**2)*36);
 const glint=Math.max(0,-.45*x+.46*y+.765*z)**35;
 diffuse[i]=.79+.26*y-.115*x+.09*z+.18*strip-.18*Math.exp(-((ry+.28)**2)*15);
 spec[i]=19*strip+50*glint+28*((1-z)**4);
}
function render(fast){
 rotate();
 const cw=canvas.clientWidth,ch=canvas.clientHeight;
 if(!cw||!ch)return;
 dpr=Math.min(fast?1:Math.max(1.7,devicePixelRatio),Math.sqrt((fast?650000:3800000)/(cw*ch)));
 const width=Math.round(cw*dpr),height=Math.round(ch*dpr);
 if(width!==W||height!==H){
   canvas.width=W=width;canvas.height=H=height;
   zbuf=new Float32Array(W*H);ids=new Uint32Array(W*H);buffer=ctx.createImageData(W,H);
 }
 zbuf.fill(-Infinity);ids.fill(0);buffer.data.fill(0);
 const s=scale*dpr,ox=W/2+panX*dpr-dot(center,right)*s,oy=H/2+panY*dpr+dot(center,up)*s;
 for(let index=0;index<parts.length;index++){
   const p=parts[index];if(!p.group.show)continue;
   const {v,norm,f,vp}=p;
   let minX=W,minY=H,maxX=0,maxY=0;
   for(let k=0,j=0;k<v.length;k+=3,j+=5){
     const x=v[k], y=v[k+1], z=v[k+2];
     const u=norm[k],w=norm[k+1],l=norm[k+2];
     const X=vp[j]=(x*right[0]+y*right[1])*s+ox;
     const Y=vp[j+1]=oy-(x*up[0]+y*up[1]+z*up[2])*s;
     vp[j+2]=x*depth[0]+y*depth[1]+z*depth[2];
     const sign=(u*depth[0]+w*depth[1]+l*depth[2])<0?-127:127;
     vp[j+3]=127.5+sign*(u*right[0]+w*right[1]);
     vp[j+4]=127.5+sign*(u*up[0]+w*up[1]+l*up[2]);
     minX=Math.min(minX,X);maxX=Math.max(maxX,X);minY=Math.min(minY,Y);maxY=Math.max(maxY,Y);
   }
   if(minX>=W||maxX<=0||minY>=H||maxY<=0)continue;
   const highlight=p.group===selection;
   const [r,g,b]=highlight?[255,150,48]:p.rgb;
   for(let i=0;i<f.length;i+=3)triangle(vp,f[i]*5,f[i+1]*5,f[i+2]*5,index+1,r,g,b);
 }
 if(demoActive)drawAir(s,ox,oy);
 if(!fast)shade(s);
 ctx.putImageData(buffer,0,0);
 if(demoActive&&!selection&&id('view').value==='mechanism'&&ch>300)labelMechanism(s,ox,oy);
 widgets();
}
function triangle(v,a,b,c,index,r,g,blue){
 // Horizontal spans use the same half-open pixel convention on shared edges.
 if(v[a+1]>v[b+1]){let t=a;a=b;b=t}
 if(v[b+1]>v[c+1]){let t=b;b=c;c=t}
 if(v[a+1]>v[b+1]){let t=a;a=b;b=t}
 const x0=v[a],y0=v[a+1],x1=v[b],y1=v[b+1],x2=v[c],y2=v[c+1];
 const first=Math.max(0,Math.ceil(y0)),last=Math.min(H,Math.ceil(y2));
 if(first>=last||Math.max(x0,x1,x2)<0||Math.min(x0,x1,x2)>=W)return;
 const dy1=y1-y0,dy2=y2-y0,dx1=x1-x0,dx2=x2-x0;
 const det=dx1*dy2-dx2*dy1;
 if(Math.abs(det)<1e-8)return;
 const dz1=v[b+2]-v[a+2],dz2=v[c+2]-v[a+2];
 const du1=v[b+3]-v[a+3],du2=v[c+3]-v[a+3];
 const dw1=v[b+4]-v[a+4],dw2=v[c+4]-v[a+4];
 const zx=(dz1*dy2-dz2*dy1)/det,zy=(dz2*dx1-dz1*dx2)/det;
 const ux=(du1*dy2-du2*dy1)/det,uy=(du2*dx1-du1*dx2)/det;
 const wx=(dw1*dy2-dw2*dy1)/det,wy=(dw2*dx1-dw1*dx2)/det;
 const pix=buffer.data;
 for(let y=first;y<last;y++){
   const dy=y-y0,xa=x0+dx2*dy/dy2,xb=y<y1?x0+dx1*dy/dy1:x1+(x2-x1)*(y-y1)/(y2-y1);
   const from=Math.max(0,Math.ceil(Math.min(xa,xb))),to=Math.min(W,Math.ceil(Math.max(xa,xb)));
   const dx=from-x0;
   let z=v[a+2]+zx*dx+zy*dy,u=v[a+3]+ux*dx+uy*dy,w=v[a+4]+wx*dx+wy*dy;
   for(let j=y*W+from,end=y*W+to;j<end;j++,z+=zx,u+=ux,w+=wx){
     if(z<=zbuf[j])continue;
     zbuf[j]=z;ids[j]=index;
     const q=(u|0)+((w|0)<<8),k=diffuse[q],h=spec[q];
     pix[j*4]=r*k+h;pix[j*4+1]=g*k+h;pix[j*4+2]=blue*k+h;pix[j*4+3]=255;
   }
 }
}
// Parallel light rays sampled from the sky. Each texel stores the highest
// visible surface along the ray. Motion and section changes invalidate the maps.
const N=900;
let lightMaps=[], lit='';
function lighting(){
 const key=parts.map(p=>+p.group.show).join('');
 if(lit===key)return;
 lit=key;
 const {lo,hi}=size();
 lightMaps=[];
 if(!isFinite(lo[0]))return;
 for(const [a,b] of [[-.35,-.3],[-.23,.3],[.3,.25],[.25,-.5],[-.25,-.38]]){
   const map=new Float32Array(N*N);map.fill(-Infinity);
   const L=lo[0]-Math.max(a*lo[2],a*hi[2]),B=lo[1]-Math.max(b*lo[2],b*hi[2]);
   const k=(N-3)/Math.max(hi[0]-lo[0]+Math.abs(a)*(hi[2]-lo[2]),hi[1]-lo[1]+Math.abs(b)*(hi[2]-lo[2]),1);
   lightMaps.push({a,b,k,L,B,map});
   for(const p of parts)if(p.group.show){
     const {v,vp,f}=p;
     for(let q=0;q<v.length;q+=3){
       vp[q]=(v[q]-a*v[q+2]-L)*k+1;
       vp[q+1]=(v[q+1]-b*v[q+2]-B)*k+1;
       vp[q+2]=v[q+2];
     }
     for(let t=0;t<f.length;t+=3){
       let i=f[t]*3,j=f[t+1]*3,h=f[t+2]*3;
       if(vp[i+1]>vp[j+1]){let tmp=i;i=j;j=tmp}
       if(vp[j+1]>vp[h+1]){let tmp=j;j=h;h=tmp}
       if(vp[i+1]>vp[j+1]){let tmp=i;i=j;j=tmp}
       const x=vp[i],y=vp[i+1],z=vp[i+2];
       const u=vp[j]-x,w=vp[j+1]-y,d=vp[j+2]-z;
       const U=vp[h]-x,W=vp[h+1]-y,D=vp[h+2]-z;
       const det=u*W-w*U;
       if(Math.abs(det)<1e-8)continue;
       const zx=(d*W-w*D)/det,zy=(D*u-U*d)/det;
       for(let py=Math.ceil(y);py<y+W;py++){
         const dy=py-y,xa=x+U*dy/W,xb=dy<w?x+u*dy/w:x+u+(U-u)*(dy-w)/(W-w);
         for(let px=Math.ceil(Math.min(xa,xb)),max=Math.max(xa,xb);px<max;px++){
           const q=px+py*N;
           map[q]=Math.max(map[q],z+zx*(px-x)+zy*dy);
         }
       }
     }
   }
 }
}
function shade(s){
 lighting();
 // Screen-space contact shading with a fine contour on depth discontinuities.
 const pix=buffer.data, radius=Math.max(2,Math.round(4*dpr)), D=radius*W;
 const ux=dot(center,right)-(W/2+panX*dpr)/s,uy=dot(center,up)+(H/2+panY*dpr)/s;
 for(let y=radius;y<H-radius;y++)for(let j=y*W+radius,end=y*W+W-radius;j<end;j++){
   const i=ids[j];if(!i)continue;
   const z=zbuf[j],dz=2.3/s;
   const line=i!==ids[j-1]||i!==ids[j+1]||i!==ids[j-W]||i!==ids[j+W]||z-zbuf[j-1]>dz||z-zbuf[j-W]>dz;
   const t=z+dz*radius*.55;
   const occ=(zbuf[j-radius]>t)+(zbuf[j+radius]>t)+(zbuf[j-D]>t)+(zbuf[j+D]>t)+(zbuf[j-D-radius]>t)+(zbuf[j-D+radius]>t);
   const q=ux+(j-y*W)/s,h=uy-y/s;
   const X=right[0]*q+up[0]*h+depth[0]*z,Y=right[1]*q+up[1]*h+depth[1]*z,Z=up[2]*h+depth[2]*z;
   let block=0;
   for(let p=0;p<lightMaps.length;p++){
     const l=lightMaps[p];
     const u=Math.round((X-l.a*Z-l.L)*l.k+1),v=Math.round((Y-l.b*Z-l.B)*l.k+1);
     const gap=l.map[u+v*N]-Z;
     if(gap>3/l.k)block+=.021+.042/(1+gap*.1);
   }
   const k=(line?.74:1)-.05*occ-block;
   pix[j*4]*=k;pix[j*4+1]*=k;pix[j*4+2]*=k;
 }
}
function widgets(){
 const raw=(small.matches?64:92)/scale, base=10**Math.floor(Math.log10(raw)),len=[5,2,1].find(x=>x*base<=raw)*base;
 id('bar').style.width=len*scale+'px';
 id('unit').textContent=len.toLocaleString('de-DE',{maximumSignificantDigits:4})+' mm';
 let svg='';
 for(const a of [0,1,2].sort((a,b)=>depth[a]-depth[b])){
   const x=right[a]*31,y=-up[a]*31,k=['#b3442d','#158366','#235eae'][a];
   if(x*x+y*y<30)continue;
   svg+='<line stroke="'+k+'" x2="'+x+'" y2="'+y+'" stroke-width="2.1"/><text fill="'+k+'" text-anchor="middle" x="'+1.33*x+'" y="'+(1.33*y+4)+'" font-size="12" font-weight="650">'+'XYZ'[a]+'</text>';
 }
 id('cube').innerHTML=svg+'<circle r="3.3" fill="#43565d"/>';
}
function setPanel(open){
 $('aside').hidden=!open;
 id('screen').hidden=!open||!small.matches;
 id('panel').setAttribute('aria-pressed',String(open));
}
function select(group,scroll=false){
 selection=group;
 if(group){
   group.show=true;
   id('sel').textContent=group.id+' · '+group.name;
   if(scroll){
     id('query').value='';filter();
     group.row.scrollIntoView({block:'nearest'});
   }
   if(small.matches)setPanel(false);
 }
 refresh();
}
function refresh(){
 let count=0;
 for(const g of groups.values()){
   if(g.show)count+=g.qty;
   g.row.classList.toggle('dim',!g.show);
   g.row.classList.toggle('active',g===selection);
   g.eye.innerHTML=icon(g.show?'eye':'off');
   g.eye.title=g.id+(g.show?' ausblenden':' einblenden');
   g.eye.setAttribute('aria-label',g.eye.title);
   g.item.setAttribute('aria-pressed',g===selection);
 }
 const clipped=demoActive?sections.filter(s=>s.part.group.show&&!s.part.f.length).length:0;
 id('summary').textContent=(count-clipped)+' von '+parts.length+' Teilen sichtbar';
 id('selection').hidden=!selection;
 id('boot').hidden=count>0;
 id('boot').textContent='Alle Teile ausgeblendet. Mit R die Ansicht zurücksetzen.';
 draw();
}
function filter(){
 const q=id('query').value.trim().toLowerCase();
 let n=0;
 for(const g of groups.values()){
   g.row.hidden=!(g.id+' '+g.name).toLowerCase().includes(q);
   if(!g.row.hidden)n++;
 }
 id('size').textContent=q?n+' / '+groups.size:groups.size;
 id('empty').hidden=n>0;
}
function toggle(g){
 g.show=!g.show;
 if(g===selection)selection=null;
 refresh();
 if(g.show&&parts.every(p=>!p.group.show||p.group===g))fit();
}
function createList(){
 const ordered=[...groups.values()].sort((a,b)=>a.id.localeCompare(b.id,'de',{numeric:true}));
 for(const g of ordered){
   const e=g.row=document.createElement('div');
   e.className='row';
   e.innerHTML='<button class="item"><span class="id"></span><i class="dot"></i><span class="name"></span><span class="quantity"></span></button><button class="eye icon"></button>';
   e.querySelector('.id').textContent=g.id;e.querySelector('.dot').style.background=g.color;
   e.querySelector('.name').textContent=g.name;e.querySelector('.quantity').textContent=g.qty;
   g.eye=e.querySelector('.eye');g.eye.onclick=()=>toggle(g);
   g.item=e.querySelector('.item');g.item.onclick=()=>select(g===selection?null:g);
   id('list').appendChild(e);
 }
 id('list').insertAdjacentHTML('beforeend','<p id="empty" style="padding:18px">Keine passenden Teile</p>');
 filter();
 const {lo,hi}=size();
 id('info').textContent='X × Y × Z   '+lo.map((x,k)=>(hi[k]-x).toLocaleString('de-DE',{maximumFractionDigits:2})).join(' × ')+' mm';
}
function setMode(pan){
 moving=pan;
 canvas.classList.toggle('move',pan);
 id('spin').setAttribute('aria-pressed',!pan);
 id('pan').setAttribute('aria-pressed',pan);
 id('mode').textContent=pan?'verschiebt':'dreht';
}
function setView(key){
 if(!(key in presets))return;
 [yaw,pitch]=presets[key];id('view').value=key;fit();
}
function all(){
 for(const g of groups.values())g.show=true;
 select(null);id('query').value='';filter();fit();
 if(small.matches)setPanel(false);
}
function reset(){
 if(demoActive)endDemo();
 all();setMode(false);setView('start');id('list').scrollTop=0;
}
function events(){
 id('reset').onclick=reset;id('all').onclick=all;
 id('view').onchange=e=>setView(e.target.value);
 id('fit').onclick=fit;id('plus').onclick=()=>zoom(1.3);id('minus').onclick=()=>zoom(1/1.3);
 id('spin').onclick=()=>setMode(false);id('pan').onclick=()=>setMode(true);
 id('query').oninput=filter;id('panel').onclick=()=>setPanel($('aside').hidden);
 id('screen').onclick=()=>setPanel(false);id('help').onclick=()=>{if(playing)setPlaying(false);$('dialog').showModal()};id('close').onclick=()=>$('dialog').close();
 id('solo').onclick=()=>{
   if(!selection)return;
   if(playing)setPlaying(false);
   for(const g of groups.values())g.show=g===selection;
   refresh();fit();
 };
 id('hide').onclick=()=>selection&&toggle(selection);
 id('deselect').onclick=()=>select(null);
 window.addEventListener('keydown',e=>{
   if(e.target.matches('input,select')||$('dialog').open||e.altKey||e.ctrlKey||e.metaKey)return;
   const cmd={r:'reset',f:'fit',i:'solo',h:'hide',escape:'deselect','+':'plus','-':'minus'}[e.key.toLowerCase()];
   if(cmd){e.preventDefault();id(cmd).click()}
 });
 const pointers=new Map();
 let drag=false,pan=false,origin;
 const xy=e=>{
   const r=canvas.getBoundingClientRect();return [e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2];
 };
 function gesture(){
   const [a,b]=pointers.values();
   return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))];
 }
 canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onpointerdown=e=>{
   canvas.setPointerCapture(e.pointerId);
   origin=xy(e);
   pointers.set(e.pointerId,origin);
   drag=pointers.size>1;
   pan=moving||e.shiftKey||e.button!==0;
 };
 canvas.onpointermove=e=>{
   const old=pointers.get(e.pointerId);if(!old)return;
   const pos=xy(e),dx=pos[0]-old[0],dy=pos[1]-old[1];
   if(!drag&&Math.hypot(pos[0]-origin[0],pos[1]-origin[1])<3)return;
   drag=true;
   const multi=pointers.size>=2,before=multi&&gesture();
   pointers.set(e.pointerId,pos);
   if(multi){
     const after=gesture();
     panX+=after[0]-before[0];panY+=after[1]-before[1];
     zoom(after[2]/before[2],after[0],after[1]);
   }else if(pan){panX+=dx;panY+=dy;draw(true)}
   else{
     yaw-=dx*.009;pitch=Math.max(-pi/2,Math.min(pi/2,pitch+dy*.009));
     id('view').value='free';draw(true);
   }
 };
 canvas.onpointerup=e=>{
   pointers.delete(e.pointerId);
   if(!drag&&e.button===0&&ids){
     const [x,y]=xy(e),i=ids[Math.floor(x*dpr+W/2)+Math.floor(y*dpr+H/2)*W];
     const g=parts[i-1]?.group;
     select(!g||g===selection?null:g,true);
   }else draw();
 };
 canvas.onpointercancel=e=>pointers.delete(e.pointerId);
 canvas.onwheel=e=>{
   e.preventDefault();zoom(Math.exp(Math.max(-.55,Math.min(.55,-.00165*e.deltaY*(e.deltaMode===1?25:1)))),...xy(e));
 };
 small.onchange=()=>setPanel(!small.matches);
 new ResizeObserver(fit).observe(canvas);
}
async function start(){
 const packed=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
 const bytes=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 let i=0;
 for(const p of parts){
   p.v=new Float32Array(bytes,i,p.n);i+=4*p.n;
   p.norm=new Float32Array(bytes,i,p.n);i+=4*p.n;
   p.f=new Uint32Array(bytes,i,p.l);i+=4*p.l;
   p.vp=new Float64Array(5*p.n/3);
   p.rgb=p.color.slice(1).match(/../g).map(a=>parseInt(a,16));
   if(!groups.has(p.id))groups.set(p.id,{id:p.id,name:p.name,color:p.color,qty:0,show:true});
   p.group=groups.get(p.id);p.group.qty++;
 }
 if(i!==bytes.byteLength)throw Error('Netzdaten unvollständig');
 createList();setPanel(!small.matches);events();ready=true;reset();
 if(hasMotor)setupDemo();
}
start().catch(e=>{console.error(e);id('boot').textContent='Modell nicht geladen. Bitte mit einem aktuellen Browser öffnen.'});
