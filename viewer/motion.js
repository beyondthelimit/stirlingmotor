// The build's small test fixture has no G 30 mechanism.
const hasMotor=/*MOTOR*/;
let demoActive=false,playing=false,angle=0,lastTime,previousView;
let displacerX,pistonX,cutActive=false;
const drives=[];
const sections=[];

// Coordinates in mm, matching src/check.py and Bewegung.csv. Rotate in XZ
// about the original wrist pin, then move that pin along the cylinder axis.
function linkage(r,length,a){
 const dz=r*Math.sin(a);
 return {x:216+r*Math.cos(a)-Math.sqrt(length*length-dz*dz),tilt:Math.asin(dz/length)};
}
const displacer=linkage(9,62,pi/2),piston=linkage(6,80,0);
function positionMotor(degrees){
 const a=degrees*pi/180,d=linkage(9,62,a+pi/2),w=linkage(6,80,a);
 displacerX=d.x;pistonX=w.x;
 for(const {part,base,origin,rod} of drives){
   if(degrees===0||degrees===360){
     part.v.set(base.v);part.norm.set(base.norm);part.bounds=base.bounds.slice();
     continue;
   }
   const pos=origin===displacer?d:w;
   const pivot=origin?origin.x:216,tx=origin?pos.x:216;
   const rot=origin?(rod?pos.tilt-origin.tilt:0):a;
   const c=Math.cos(rot),s=Math.sin(rot);
   const {v,norm,bounds}=part;
   bounds[0]=bounds[2]=Infinity;bounds[3]=bounds[5]=-Infinity;
   for(let i=0;i<v.length;i+=3){
     const x=base.v[i]-pivot,z=base.v[i+2]-80;
     v[i]=tx+x*c-z*s;v[i+2]=80+x*s+z*c;
     norm[i]=base.norm[i]*c-base.norm[i+2]*s;
     norm[i+2]=base.norm[i]*s+base.norm[i+2]*c;
     bounds[0]=Math.min(bounds[0],v[i]);bounds[3]=Math.max(bounds[3],v[i]);
     bounds[2]=Math.min(bounds[2],v[i+2]);bounds[5]=Math.max(bounds[5],v[i+2]);
   }
 }
 lit='';
}

// Cut stationary housings through the air passage. Offset the plane slightly
// from Z=85 to avoid coplanar vertices. Close holes by even/odd scan conversion
// of the intersection segments, preserving bores and internal passages.
function sectionMesh(part){
 const z=84.999,points=[],normals=[],faces=[],edges=[];
 const {v,norm,f}=part;
 function vertex(x,y,h,nx,ny,nz){
   normals.push(nx,ny,nz);
   return points.push(x,y,h)/3-1;
 }
 for(let i=0;i<f.length;i+=3){
   const poly=[],hits=[];
   for(let j=0;j<3;j++){
     const a=f[i+j]*3,b=f[i+(j+1)%3]*3;
     if(v[a+2]<z)poly.push(vertex(v[a],v[a+1],v[a+2],norm[a],norm[a+1],norm[a+2]));
     if((v[a+2]<z)===(v[b+2]<z))continue;
     const t=(z-v[a+2])/(v[b+2]-v[a+2]);
     const lerp=(arr,k)=>arr[a+k]+t*(arr[b+k]-arr[a+k]);
     const x=lerp(v,0),y=lerp(v,1);
     hits.push({x,y});
     poly.push(vertex(x,y,z,lerp(norm,0),lerp(norm,1),lerp(norm,2)));
   }
   for(let k=2;k<poly.length;k++)faces.push(poly[0],poly[k-1],poly[k]);
   if(hits.length===2&&hits[0].y!==hits[1].y)edges.push(hits.sort((a,b)=>a.y-b.y));
 }
 const levels=[...new Set(edges.flat().map(p=>p.y))].sort((a,b)=>a-b);
 const xAt=([a,b],y)=>a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y);
 const cap=(edge,y)=>vertex(xAt(edge,y),y,z,0,0,1);
 for(let i=1;i<levels.length;i++){
   const low=levels[i-1],high=levels[i],mid=(low+high)/2;
   if(high-low<1e-8)continue;
   const row=edges.filter(([a,b])=>a.y<mid&&b.y>mid).sort((a,b)=>xAt(a,mid)-xAt(b,mid));
   for(let k=1;k<row.length;k+=2){
     const l=row[k-1],r=row[k];
     const a=cap(l,low),b=cap(r,low),c=cap(r,high),d=cap(l,high);
     faces.push(a,b,c,a,c,d);
   }
 }
 return {v:new Float32Array(points),norm:new Float32Array(normals),f:new Uint32Array(faces),vp:new Float64Array(5*points.length/3)};
}
function setCut(on){
 cutActive=on;
 for(const s of sections){
   if(on&&!s.cut)s.cut=sectionMesh(s.part);
   Object.assign(s.part,on?s.cut:s.full);
 }
 id('cut').setAttribute('aria-pressed',String(on));
 lit='';refresh();
}

// Schematic gas areas at the section plane. Use the same depth test as the
// model so the piston, rod and cylinder walls can occlude the colored areas.
function drawAir(s,ox,oy){
 const show=cutActive&&depth[2]>0&&['02','03','04','05','09','10'].every(k=>groups.get(k).show);
 id('legend').hidden=!show;
 if(!show)return;
 const z=84.999,v=new Float64Array(20);
 function area(x1,x2,y1,y2,hot=false){
   for(let j=0;j<4;j++){
     const x=j<2?x1:x2,y=j===0||j===3?y1:y2;
     v[j*5]=ox+s*(x*right[0]+y*right[1]);
     v[j*5+1]=oy-s*(x*up[0]+y*up[1]+z*up[2]);
     v[j*5+2]=x*depth[0]+y*depth[1]+z*depth[2];
     v[j*5+3]=v[j*5+4]=127;
   }
   const color=hot?[255,113,61]:[48,157,227];
   triangle(v,0,5,10,0,...color);
   triangle(v,0,10,15,0,...color);
 }
 const r=Math.sqrt(15**2-5**2),b=Math.sqrt(8**2-5**2);
 area(25,displacerX-118,-34-r,-34+r,true);
 area(displacerX-66,100,-34-r,-34+r);
 area(104,108,-37,50);
 area(100,106,-36,-32);
 area(106,114,32,36);
 area(114,pistonX-14,34-b,34+b);
}
function labelMechanism(s,ox,oy){
 const width=W/dpr,height=H/dpr;
 ctx.save();ctx.scale(dpr,dpr);
 ctx.font='600 '+(width<500?11:13)+'px "Segoe UI",sans-serif';
 ctx.textAlign='center';ctx.textBaseline='middle';
 function label(key,text,x,y,z,dx,dy){
   const px=ox+s*(x*right[0]+y*right[1]),py=oy-s*(x*up[0]+y*up[1]+z*up[2]);
   if(px<0||px>=W||py<0||py>=H||parts[ids[Math.round(py)*W+Math.round(px)]-1]?.id!==key)return;
   const u=px/dpr,v=py/dpr,w=ctx.measureText(text).width+18;
   const left=Math.max(8,Math.min(width-w-8,u+dx-w/2)),top=v+dy-13;
   if(top<10||top+26>height-60||(top<64&&(left<225||left+w>width-105)))return;
   ctx.beginPath();ctx.moveTo(u,v);ctx.lineTo(left+w/2,top+13);
   ctx.strokeStyle='#446470';ctx.lineWidth=1.3;ctx.stroke();
   ctx.fillStyle='white';ctx.beginPath();ctx.arc(u,v,3,0,2*pi);ctx.fill();ctx.stroke();
   ctx.beginPath();ctx.roundRect(left,top,w,26,6);
   ctx.fillStyle='#fffffff5';ctx.fill();ctx.strokeStyle='#c6d6db';ctx.stroke();
   ctx.fillStyle='#173944';ctx.fillText(text,left+w/2,top+13);
 }
 const span=Math.min(width*.13,115);
 label('04','Verdränger',displacerX-92,-34,94,-span,-Math.max(58,span*.7));
 label('10','Arbeitskolben',pistonX-10,34,87.9,span,-Math.max(48,span*.55));
 label('16','Schwungrad',269,-7,80,span*.65,Math.max(65,span*.8));
 ctx.restore();
}

const phases=[
 ['Abkühlen','Der Verdränger schiebt Luft zum Kühlblock. Dort gibt sie Wärme ab.'],
 ['Verdichten','Das Schwungrad treibt den Arbeitskolben an. Er verdichtet die Luft.'],
 ['Erwärmen','Der Verdränger schiebt Luft zum heißen Ende. Die Luft nimmt Wärme auf.'],
 ['Expandieren','Die Luft dehnt sich aus. Der Arbeitskolben treibt die Kurbel an.']
];
function setAngle(value){
 angle=value;
 positionMotor(value);
 const rounded=Math.round(value);
 id('crank').value=rounded;
 id('angle').value=rounded+'°';
 const [title,description]=phases[Math.floor(rounded%360/90)];
 if(id('phase').textContent!==title){
   id('phase').textContent=title;
   id('description').textContent=description;
 }
}
function animate(now){
 const dt=lastTime===undefined?0:now-lastTime;
 lastTime=now;
 setAngle((angle+dt*.03*Number(id('speed').value))%360);
 render(true);
 frame=requestAnimationFrame(animate);
}
function setPlaying(on){
 playing=on;
 id('play').innerHTML=icon(on?'pause':'play');
 id('play').title=on?'Pause':'Abspielen';
 id('play').setAttribute('aria-label',id('play').title);
 clearTimeout(timer);
 cancelAnimationFrame(frame);
 lastTime=undefined;
 if(on)frame=requestAnimationFrame(animate);
 else draw();
}
function showTransport(on){
 demoActive=on;
 $('section').classList.toggle('demo',on);
 id('transport').hidden=!on;
 if(!on)id('legend').hidden=true;
 id('demo').setAttribute('aria-pressed',String(on));
 id('demo').querySelector('svg').outerHTML=icon(on?'x':'play');
 id('demoLong').textContent=on?'Demo beenden':'Funktionsdemo';
 id('demoShort').textContent=on?'Ende':'Demo';
 id('view').querySelector('[value=mechanism]').hidden=!on;
}
function startDemo(){
 previousView={yaw,pitch,view:id('view').value,selection,moving,query:id('query').value,
   visible:new Set([...groups.values()].filter(g=>g.show))};
 showTransport(true);
 setAngle(0);setCut(true);
 all();setMode(false);setView('mechanism');
 setPlaying(!matchMedia('(prefers-reduced-motion: reduce)').matches);
}
function endDemo(){
 setPlaying(false);setAngle(0);setCut(false);showTransport(false);
 const old=previousView;
 for(const g of groups.values())g.show=old.visible.has(g);
 yaw=old.yaw;pitch=old.pitch;id('view').value=old.view;
 id('query').value=old.query;filter();setMode(old.moving);select(old.selection);fit();
}
function setupDemo(){
 for(const part of parts){
   const i=Number(part.id);
   const origin=[4,5,6,8,11,13].includes(i)?displacer:[10,12,14].includes(i)?piston:null;
   if(origin||[16,17,19,20,21,35].includes(i)){
     const base={v:part.v.slice(),norm:part.norm.slice(),bounds:part.bounds.slice()};
     drives.push({part,base,origin,rod:i===11||i===12});
   }
   if([2,3,9,22,34].includes(i)&&part.bounds[5]>84.999){
     const {v,norm,f,vp}=part;
     sections.push({part,full:{v,norm,f,vp}});
   }
 }
 id('demoHelp').hidden=id('demoHelp').nextElementSibling.hidden=false;
 id('demo').hidden=false;
 id('demo').onclick=()=>demoActive?endDemo():startDemo();
 id('play').onclick=()=>setPlaying(!playing);
 id('cut').onclick=()=>setCut(id('cut').getAttribute('aria-pressed')!=='true');
 id('crank').onpointerdown=()=>setPlaying(false);
 id('crank').oninput=e=>{
   if(playing)setPlaying(false);
   setAngle(e.target.valueAsNumber);draw(true);
 };
 document.addEventListener('visibilitychange',()=>{lastTime=undefined});
 if(location.hash==='#demo')startDemo();
}
