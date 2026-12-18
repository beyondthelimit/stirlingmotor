// node viewer/build.cjs [--demo]    (Node 18+, no third-party packages)
const fs=require("node:fs"), path=require("node:path"), {gzipSync}=require("node:zlib");
const demo=process.argv.includes('--demo');
const file=(...a)=>path.join(__dirname,...a);
const parts=demo?require('./sample.cjs'):JSON.parse(fs.readFileSync(file('../tmp/model.json'),'utf8'));
const meta=[], payload=[];
for(const m of parts){
  const {name,color,vertices:v,faces:f}=m;
  const id=String(m.id);
  if(!id||!name||!/^#[a-fA-F0-9]{6}$/.test(color)||!v.length||!f.length||v.length%3||f.length%3||!v.every(Number.isFinite)||!f.every(i=>Number.isInteger(i)&&i>=0&&3*i<v.length))throw Error('Fehlerhafte Netzdaten '+id);
  const bounds=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];
  // Merge coincident samples from CAD faces, retaining separate normals
  // at sharp edges. Keep all original triangle corners in world space.
  const at=[],seams=new Map(),vv=[],nn=[],ff=[];
  const point=i=>{
    if(at[i])return at[i];
    const key=v.slice(i*3,i*3+3).join(',');
    if(!seams.has(key))seams.set(key,[]);
    return at[i]=seams.get(key);
  };
  for(let i=0;i<f.length;i+=3){
    const a=3*f[i], b=3*f[i+1], c=3*f[i+2];
    const x=v[b]-v[a], y=v[b+1]-v[a+1], z=v[b+2]-v[a+2];
    const u=v[c]-v[a], t=v[c+1]-v[a+1], w=v[c+2]-v[a+2];
    const norm=[y*w-z*t,z*u-x*w,x*t-y*u];
    const mag=Math.hypot(...norm)||1;
    for(let k=0;k<3;k++) norm[k]/=mag;
    for(let r=0;r<3;r++){
      const j=f[i+r], group=point(j);
      let index=group.find(h=>nn[h]*norm[0]+nn[h+1]*norm[1]+nn[h+2]*norm[2]>.85*Math.hypot(nn[h],nn[h+1],nn[h+2]));
      if(index===undefined){
        index=vv.length;group.push(index);
        for(let d=0;d<3;d++){
          const coord=v[j*3+d];
          vv.push(coord);nn.push(0);
          bounds[d]=Math.min(bounds[d],coord);bounds[d+3]=Math.max(bounds[d+3],coord);
        }
      }
      ff.push(index/3);
      for(let d=0;d<3;d++) nn[index+d]+=norm[d];
    }
  }
  for(let j=0;j<nn.length;j+=3){
    const k=1/(Math.hypot(nn[j],nn[j+1],nn[j+2])||1);
    nn[j]*=k;nn[j+1]*=k;nn[j+2]*=k;
  }
  meta.push({id,name,color,bounds,n:vv.length,l:ff.length});
  payload.push(Buffer.from(new Float32Array(vv).buffer),Buffer.from(new Float32Array(nn).buffer),Buffer.from(new Uint32Array(ff).buffer));
}
const data=gzipSync(Buffer.concat(payload),{level:6}).toString('base64');
const html=fs.readFileSync(file('viewer.html'),'utf8')
 .replace('/*JS*/',()=>fs.readFileSync(file('viewer.js'),'utf8'))
 .replace('/*MOTION*/',()=>fs.readFileSync(file('motion.js'),'utf8').replace('/*MOTOR*/',String(!demo)))
 .replace('/*META*/',()=>JSON.stringify(meta).replace(/</g,'\\u003c'))
 .replace('/*DATA*/',()=>data);
const out=demo?file('../tmp/viewer-demo.html'):file('../output/WebViewer.html');
fs.mkdirSync(path.dirname(out),{recursive:true});
fs.writeFileSync(out,html);
if(!demo)fs.copyFileSync(file('Anleitung.txt'),file('../output/WebViewer.txt'));
console.log(out,meta.length,'Teile,',meta.reduce((s,m)=>s+m.l/3,0),'Dreiecke,',Math.round(html.length/1024),'KiB');
