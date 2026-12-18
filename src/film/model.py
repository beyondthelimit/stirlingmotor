import numpy as np,ctypes as ct,json
from math import *
from pathlib import Path
folder=Path('tmp/film')
dll=ct.CDLL(str((folder/'studio.dll').resolve()))
dll.render.argtypes=[ct.c_void_p]*3+[ct.c_int]
dll.render.restype=None
class Motor:
 def __init__(self):
  data=json.loads(Path('tmp/model.json').read_text('utf8'))
  self.parts=[]
  off=0
  self.v=[];self.n=[];self.f=[]
  for p in data:
   v=np.array(p['vertices']).reshape(-1,3)
   f=np.array(p['faces']).reshape(-1,3)
   a,b,c=v[f].transpose(1,0,2)
   n=np.cross(b-a,c-a)
   n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
   nn=np.zeros_like(v)
   for j in range(3):np.add.at(nn,f[:,j],n)
   nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-8)
   self.v.append(v);self.n.append(nn);self.f.append(f+off);off+=len(v)
   self.parts.append((int(p['id']),np.sign(v[:,1].mean()),int(p['color'][1:],16),len(v),len(f),v.mean(0)))
  self.v=np.vstack(self.v).astype('f');self.n=np.vstack(self.n).astype('f')
  self.f=np.column_stack([np.vstack(self.f),np.zeros(sum(map(len,self.f)))]).astype('i')
  self.coords=np.empty((off,5),'f')
 def draw(self,img,ids,center=(145,0,67),yaw=.47,pitch=.3,scale=3.6,pos=(1220,533),angle=0,move=None,colors={}):
  a,b,c,d=sin(yaw),cos(yaw),sin(pitch),cos(pitch)
  cam=np.array([[b,a,0],[-a*c,b*c,d],[a*d,-b*d,c]],'f').T
  proj=cam*np.array([scale*2,-scale*2,1],'f')
  offset=np.array([pos[0]*2,pos[1]*2,0],'f')-np.array(center,'f')@proj
  def project(x,y,z):return ((np.array([x,y,z])@proj+offset)/2)[:2]
  i=j=0
  for k,side,col,n,t,mid in self.parts:
   ii=slice(i,i+n);jj=slice(j,j+t);i+=n;j+=t
   if k not in ids:
    self.f[jj,3]=0;continue
   self.f[jj,3]=colors.get(k,palette.get(k,col))
   displacement=move(k,side,mid) if move else (0,0,0)
   if displacement is None:
    self.f[jj,3]=0;continue
   shift=np.array(displacement,dtype='f')
   rot=0;cx=216
   if angle:
    if k in (16,17,19,20,21,35):rot=angle
    if k in (4,5,6,8,11,13,10,12,14):
     r,L,e=(6,80,0) if k in (10,12,14) else (9,62,pi/2)
     x=lambda g:216+r*cos(g)-sqrt(L*L-(r*sin(g))**2)
     cx=x(e)
     shift[0]+=x(angle+e)-cx
     if k in (11,12):rot=asin(r*sin(angle+e)/L)-asin(r*sin(e)/L)
   mat=cam;pr=proj
   if rot:
    R=np.array([[cos(rot),0,sin(rot)],[0,1,0],[-sin(rot),0,cos(rot)]],'f')
    pt=np.array([cx,0,80],'f')
    shift+=pt-pt@R
    mat=R@cam;pr=R@proj
   self.coords[ii,:3]=self.v[ii]@pr+(shift@proj+offset)
   self.coords[ii,3:]=(self.n[ii]@mat[:,:2])*127+127.5
  dll.render(img.ctypes.data,self.coords.ctypes.data,self.f.ctypes.data,len(self.f))
  return project
palette={1:0x51677C,2:0xb1c4d2,3:0xdc8751,4:0xf1ba6d,5:0xdb803a,6:0xdae4ed,7:0xffae57,8:0xff8653,9:0xefaf50,10:0x494e58,11:0xffbd63,12:0xf2bc68,15:0x38878e,16:0xe75d30,17:0xe4edf7,19:0x36999f,20:0x36999f,21:0xe4e9ef,31:0xb2c0c6,33:0x8e9ba8,34:0x94a2b3}
allparts=set(range(1,36))
motor=Motor()
if __name__=='__main__':
 from PIL import Image
 import time
 start=time.time()
 for i in range(10):
  img=np.full((1080,1920,4),22,np.uint8)
  motor.draw(img,allparts,scale=4.8,angle=i*.1,pos=(960,550))
 print((time.time()-start)/10)
 Image.fromarray(img[:,:,2::-1]).resize((1152,648)).save(folder/'test.png')
