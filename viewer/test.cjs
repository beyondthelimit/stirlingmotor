const path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
let chromium;
try{chromium=require('playwright').chromium}catch{chromium=require(path.join(path.dirname(process.execPath),'../node_modules/playwright')).chromium}
const file=(...a)=>path.join(__dirname,...a);
const demo=process.argv.includes('--demo'),url=pathToFileURL(demo?file('../tmp/viewer-demo.html'):file('../output/WebViewer.html')).href;
const src=demo?require('./sample.cjs'):require('../tmp/model.json');
async function checkMotor(page,shot){
 await page.click('#demo');
 await page.waitForFunction(()=>playing&&angle>1);
 await page.click('#play');
 const stopped=await page.evaluate(()=>angle);
 await page.selectOption('#speed','2');
 assert(await page.evaluate(()=>!playing&&cutActive&&id('view').value==='mechanism'));
 assert.equal(await page.evaluate(()=>angle),stopped);
 const reference=require('node:fs').readFileSync(file('../output/Bewegung.csv'),'utf8')
   .trim().split(/\r?\n/).slice(1).filter((_,n)=>n%225===0||n===367).map(row=>row.split(';').map(Number));
 // Compare actual transformed meshes to the CAD sweep, including the two
 // crank pins and the ends of the connecting rods at intermediate angles.
 const error=await page.evaluate(rows=>{
   let max=0;
   const check=(x,y)=>{max=Math.max(max,Math.abs(x-y))};
   for(const [a,left,right,d,face,w,dx,dz,wx,wz,bd,bw] of rows){
     setAngle(a);
     for(const {part:p,base} of drives){
       const [x,y,z,X,Y,Z]=p.bounds;
       if(p.id==='04')check(x,left);
       if(p.id==='05')check(X,right);
       if(p.id==='10')check(x,face);
       if(p.id==='13')check((x+X)/2,d);
       if(p.id==='14')check((x+X)/2,w);
       if(p.id==='21'){
         check((x+X)/2,y<0?dx:wx);check((z+Z)/2,y<0?dz:wz);
       }
       if(p.id==='11'||p.id==='12'){
         const b=(p.id==='11'?bd:bw)*Math.PI/180;
         const min=Math.min(...Array.from({length:p.v.length/3},(_,j)=>
           (p.v[3*j]-(p.id==='11'?d:w))*Math.cos(b)+(p.v[3*j+2]-80)*Math.sin(b)));
         check(min,-3.5);
       }
       if(a===360&&(!p.v.every((v,i)=>v===base.v[i])||!p.norm.every((v,i)=>v===base.norm[i])))throw Error('Nullstellung');
     }
   }
   return max;
 },reference);
 console.log('Abweichung zur Bewegungstabelle (mm)',error);
 assert(error<.003);
 await page.locator('#crank').press('Home');
 for(const [deg,phase] of [[0,'Abkühlen'],[90,'Verdichten'],[180,'Erwärmen'],[270,'Expandieren']]){
   await page.locator('#crank').fill(String(deg));
   assert.equal(await page.innerText('#phase'),phase);
 }
 await shot('schnitt');
 assert(await page.isVisible('#legend'));
 await page.click('#cut');
 assert(await page.evaluate(()=>!cutActive&&sections.every(s=>s.part.v===s.full.v)));
 await page.click('#play');
 await page.waitForFunction(()=>angle>275);
 await page.locator('#crank').press('Home');
 assert(await page.evaluate(()=>!playing&&angle===0));
 await page.click('#demo');
 assert(await page.evaluate(()=>!demoActive&&id('view').value==='start'&&id('transport').hidden));
 await page.emulateMedia({reducedMotion:'reduce'});
 await page.goto(url+'#demo');
 await page.reload();
 await page.waitForSelector('#transport');
 assert(await page.evaluate(()=>!playing&&angle===0&&cutActive));
 await page.setViewportSize({width:390,height:810});
 await shot('mobil');
 assert(await page.evaluate(()=>document.body.scrollWidth===innerWidth&&canvas.clientHeight>300));
 await page.click('#play');await page.click('#reset');
 assert(await page.evaluate(()=>!demoActive&&!playing&&!cutActive&&angle===0));
 await page.setViewportSize({width:1366,height:810});
}
(async()=>{
 const b=await chromium.launch({channel:process.argv.includes('--edge')?'msedge':'chrome',headless:true});
 try{
 const errors=[];
 const page=await b.newPage({viewport:{width:1366,height:810}});
 page.on('pageerror',e=>{errors.push(e.message);console.error(e)});
 page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push(req.url())});
 await page.context().setOffline(true);
 await page.goto(url);
 const shot=async n=>{await page.waitForTimeout(330);await page.screenshot({path:file('../tmp/'+(demo?'demo':'viewer')+'-'+n+'.png')})};
 await shot(1);
 const first=await page.evaluate(()=>({count:parts.length,visible:parts.filter(p=>p.group.show).length,mode:id('view').value,scale,summary:id('summary').innerText,info:id('info').innerText,W,H}));
 console.log(await b.version(),first);
 assert.equal(first.visible,src.length);
 assert.equal(first.mode,'start');
 const meshes=await page.evaluate(()=>parts.map(p=>({id:p.id,name:p.name,vertices:Array.from(p.v),faces:Array.from(p.f)})));
 let error=0;
 for(let k=0;k<src.length;k++){
  const m=src[k],d=meshes[k];
  assert.equal(String(m.id),d.id);assert.equal(m.name,d.name);
  assert.equal(m.faces.length,d.faces.length);
  for(let i=0;i<m.faces.length;i++)for(let j=0;j<3;j++)
   error=Math.max(error,Math.abs(m.vertices[3*m.faces[i]+j]-d.vertices[3*d.faces[i]+j]));
 }
 console.log('Abweichung aller Dreiecksecken je Koordinate (mm)',error);
 assert(error<0.00002);
 assert(await page.evaluate(()=>ids.some(v=>v!==0)&&!ids.slice(0,W).some(Boolean)&&!ids.slice(-W).some(Boolean)&&!ids.some((v,i)=>v&&(i%W===0||i%W===W-1))));
 const target=await page.evaluate(()=>{
   const r=canvas.getBoundingClientRect();
   for(let j=0;j<ids.length;j++){
    const p=(Math.floor(j+ids.length/2))%ids.length;
    if(ids[p]&&ids[p]===ids[p-3]&&ids[p]===ids[p+3]&&ids[p]===ids[p-3*W]&&ids[p]===ids[p+3*W])
       return {x:r.x+(p%W)/dpr,y:r.y+Math.floor(p/W)/dpr,id:parts[ids[p]-1].id};
   }
 });
 const {x,y,id}=target;
 await page.mouse.click(x,y);
 assert.equal(await page.evaluate(()=>selection?.id),id);
 await page.click('#solo');await shot(2);
 assert(await page.evaluate(()=>parts.every(p=>p.group.show===(p.group===selection))));
 await page.click('#all');
 await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x+90,y+24,{steps:5});await page.mouse.up();
 assert.equal(await page.inputValue('#view'),'free');
 const before=await page.evaluate(()=>panX);
 await page.mouse.down({button:'right'});await page.mouse.move(x+50,y,{steps:5});await page.mouse.up({button:'right'});
 assert(Math.abs((await page.evaluate(()=>panX))-before+40)<.1);
 await page.mouse.wheel(0,-100);
 await page.waitForTimeout(270);
 assert((await page.evaluate(()=>scale))>first.scale);
 await page.selectOption('#view','front');await shot(3);
 await page.locator('.eye').first().click();assert(!(await page.evaluate(()=>parts.every(p=>p.group.show))));
 await page.click('#reset');await page.waitForTimeout(300);
 assert(await page.evaluate(()=>parts.every(p=>p.group.show)&&!selection&&id('view').value==='start'));
 assert.equal(await page.evaluate(()=>scale),first.scale);
 await page.fill('#query',src[0].name);assert(await page.locator('.row:visible').count()>=1);
 await page.fill('#query','');
 if(!demo)await checkMotor(page,shot);
 else assert(await page.isHidden('#demo'));
 await page.setViewportSize({width:390,height:810});await shot(4);
 await page.click('#panel');await page.locator('.item').first().click();await shot(5);
 assert(await page.evaluate(()=>!!selection&&$('aside').hidden));
 assert.deepEqual(errors,[]);
 console.log('Offline-Start, Geometrie, Auswahl, Isolation, Drehen, Verschieben, Zoom, Ansicht, Ausblenden, Reset, Suche und schmales Fenster OK.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
