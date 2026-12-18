const path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
let chromium;
try{chromium=require('playwright').chromium}catch{chromium=require(path.join(path.dirname(process.execPath),'../node_modules/playwright')).chromium}
const file=(...a)=>path.join(__dirname,...a);
const demo=process.argv.includes('--demo'),url=pathToFileURL(demo?file('../tmp/viewer-demo.html'):file('../output/WebViewer.html')).href;
const src=demo?require('./sample.cjs'):require('../tmp/model.json');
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
 await page.setViewportSize({width:390,height:810});await shot(4);
 await page.click('#panel');await page.locator('.item').first().click();await shot(5);
 assert(await page.evaluate(()=>!!selection&&$('aside').hidden));
 assert.deepEqual(errors,[]);
 console.log('Offline-Start, Geometrie, Auswahl, Isolation, Drehen, Verschieben, Zoom, Ansicht, Ausblenden, Reset, Suche und schmales Fenster OK.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
