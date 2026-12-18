from cad import *
from collections import Counter
import csv
model=build()
def compare(s,t):
 b,c=bounds(s),bounds(t)
 assert BRepCheck_Analyzer(t).IsValid()
 assert max(abs(p-q) for p,q in zip(b,c))<.0001,(b,c)
 assert abs(vol(s)-vol(t))<.0001,(vol(s),vol(t))
 return b
initial=[s for i,s in model]
check=read('output/STEP/G30-00.step')
solids=list(objects(check))
assert len(solids)==len(model)
manifest=json.load(open('tmp/model.json'))
with open('output/STEP-Pruefung.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(['Datei','Pos','Teil','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax','Volumen mm³','BRep'])
 seen=set()
 for (i,s),m,t in zip(model,manifest,solids):
  assert int(m['id'])==i
  vs,fs=mesh(s);assert m['vertices']==vs and m['faces']==fs
  for k in ([0,i] if i<30 and i not in seen else [0]):
   path='G30-%02d.step'%k
   h=read('output/STEP/'+path) if k else t
   b=compare(s,h)
   w.writerow([path,'%02d'%i,spec[i][0],*b,round(vol(h),6),'OK'])
  seen.add(i)
print('STEP OK',bounds(check),flush=True)
def pose(deg):
 a=radians(deg);out=[]
 for (i,s) in model:
  u=-1 if bounds(s)[1]<0 else 1
  if i in (4,5,6,8,10,11,12,13,14):
   u=-1 if i in (4,5,6,8,11,13) else 1
   r,L,theta=(9,62,pi/2) if u<0 else (6,80,0)
   def xp(q):return 216+r*cos(q)-sqrt(L**2-r**2*sin(q)**2)
   def beta(q):return asin(r*sin(q)/L)
   if i in (11,12):s=turn(s,(xp(theta),0,80),beta(a+theta)-beta(theta))
   s=move(s,xp(a+theta)-xp(theta),0,0)
  if i in (16,19,20,21,35):s=turn(s,(216,0,80),a)
  out.append((i,s,bounds(s)))
 return out
moving={4,5,6,8,10,11,12,13,14,16,19,20,21,35}
n=0
envelopes=[]
with open('output/Huellmasse.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(('Instanz','Pos','Teil','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax'))
 for j,(i,s) in enumerate(model,1):
  b=bounds(s)
  if i in (4,5,6,8,13):
   b[0]+=145-(216-sqrt(62**2-81));b[3]+=163-(216-sqrt(62**2-81))
  if i in (10,14):b[0]-=12
  if i in (11,12):
   r=9 if i==11 else 6
   b[0],b[3],b[2],b[5]=(145 if i==11 else 130)-3.5,219.5+r,76.5-r,83.5+r
  if i in (21,35):
   r=(12 if b[1]<0 else 9) if i==21 else hypot(15,1.5)
   b[0],b[3],b[2],b[5]=216-r,216+r,80-r,80+r
  envelopes.append(b)
  w.writerow([j,'%02d'%i,spec[i][0],*[round(v,5) for v in b]])
for deg in range(0,360,5):
 parts=pose(deg)
 for (i,s,b),q in zip(parts,envelopes):
  assert all(q[k]-.00001<=b[k] and q[k+3]+.00001>=b[k+3] for k in range(3)),(i,b,q)
 for (i,s,b),(j,t,c) in itertools.combinations(parts,2):
  if deg and i not in moving and j not in moving:continue
  if min(min(b[k+3],c[k+3])-max(b[k],c[k]) for k in range(3))<1e-6:continue
  v=vol(BRepAlgoAPI_Common(s,t).Shape());n+=1
  assert abs(v)<=1e-5,('COLLISION',deg,i,j,v)
 if deg%30==0:print(deg,n,flush=True)
print('DONE',n)
with open('output/Bewegung.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(['Grad A','D links X','D rechts X','Gabel X','W Stirn X','W Bolzen X','D Zapfen X','D Zapfen Z','W Zapfen X','W Zapfen Z','Winkel D','Winkel W'])
 for k in range(3601):
  a=radians(k/10)
  def mech(r,l,t):
   x=216+r*cos(t);z=r*sin(t)
   return x-sqrt(l*l-z*z),x,z+80,degrees(asin(z/l))
  d,x,z,b=mech(9,62,a+pi/2);p,h,j,c=mech(6,80,a)
  w.writerow([round(q,6) for q in (k/10,d-118,d-66,d,p-14,p,x,z,h,j,b,c)])
