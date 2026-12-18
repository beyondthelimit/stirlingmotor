const parts=[];
function rod(id,name,color,x,y,z,r,h,dir=0){
  const vertices=[],faces=[],N=128;
  const add=(a,b,c)=>vertices.push(x+[c,a,a][dir],y+[a,c,b][dir],z+[b,b,c][dir]);
  for(let i=0;i<N;i++){
    const a=i*2*Math.PI/N;
    for(const c of [0,h]) add(r*Math.cos(a),r*Math.sin(a),c);
    const p=i*2,q=(p+2)%(N*2);
    faces.push(p,q,p+1,p+1,q,q+1,N*2,q,p,2*N+1,p+1,q+1);
  }
  add(0,0,0);add(0,0,h);
  parts.push({id,name,color,vertices,faces});
}
rod('01','Grundplatte','#557680',120,40,0,98,10,2);
rod('02','Schwungrad','#d6ae5e',200,0,74,55,14,1);
rod('03','Erhitzerkopf','#9dabb8',10,40,75,23,50);
for(let i=0;i<20;i++)rod('04','Kühlrippe','#b3c5cc',60+i*2,40,75,29,1);
for(let i=0;i<12;i++)rod(String(i+5).padStart(2,'0'),'Lager für den Antrieb mit einem sehr langen Namen','#fbc290',104+i*7,40,75,3,7);
module.exports=parts;
