from cad import *
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from collections import Counter
import numpy as np
from pathlib import Path
pdfmetrics.registerFont(TTFont('R','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('B','C:/Windows/Fonts/arialbd.ttf'))
parts=build()
counts=Counter(i for i,s in parts)
first={}
for i,s in parts:first.setdefault(i,s)
F=((0,-1,0),X);T=(Z,X);E=(X,Y);I=((.58,-1,.64),(1,.58,0));L=((-1,0,0),(0,-1,0))
ink='#132f3d';blue='#116e77';gray='#507186';pale='#edf4f6';red='#b54323';white='#ffffff';muted='#a3b6be'
def start(name):
 global c
 c=canvas.Canvas('output/pdf/G30-'+name+'.pdf',pagesize=(420*mm,297*mm));c.setTitle('G 30  /  '+name);c.setAuthor('stirlingmotor')
def line(x,y,u,v,col=ink,w=.28,dash=None):
 c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.setDash(dash or []);c.line(x,y,u,v)
def rect(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
def txt(x,y,t,size=3.6,col=ink,b=False,align='l',mx=None):
 font='B' if b else 'R';t=str(t)
 if mx and pdfmetrics.stringWidth(t,font,size)>mx:size=mx/pdfmetrics.stringWidth(t,font,1)
 if size<2.6:print('SMALL',round(size,2),t)
 c.setFont(font,size);c.setFillColor(HexColor(col))
 {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align](x,y,t)
def head(no,title,cat='FERTIGUNG',note='Maße in mm   /   Bezugstemperatur 20 °C   /   Maßzahlen und Maßtabellen gelten gemeinsam'):
 c.scale(mm,mm);c.setLineJoin(1)
 rect(12,265,23,20,ink);txt(23.5,272,'G 30',6,white,True,'c')
 txt(41,277,cat+'     /     GAMMA-STIRLINGMOTOR',3.3,blue,True)
 txt(41,266,title,8.2,ink,True)
 txt(407,268,no,10,red,True,'r')
 line(12,260,408,260,ink,.5);line(12,19,408,19,ink,.4)
 txt(12,11,'STIRLINGMOTOR    /    REV. A',3.3,blue,True);txt(80,11,note,3.3,gray)
 txt(408,11,'PROTOTYP   •   LAUFNACHWEIS OFFEN',3.3,red,True,'r')
 c.bookmarkPage(no);c.addOutlineEntry(no+'   '+title,no)
def project(s,view,hidden=False):
 norm,horiz=view
 algo=HLRBRep_Algo();algo.Add(s);algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*norm),gp_Dir(*horiz))))
 algo.Update();algo.Hide()
 h=HLRBRep_HLRToShape(algo)
 result=[]
 for dashed,seq in [(True,[h.HCompound,h.OutLineHCompound]),(False,[h.VCompound,h.OutLineVCompound])]:
  if dashed and not hidden:continue
  for fn in seq:
   q=fn()
   if q.IsNull():continue
   for edge in objects(q,TopAbs_EDGE):
    cv=BRepAdaptor_Curve(TopoDS.Edge(edge))
    n=2 if 'Line' in str(cv.GetType()) else 121
    pts=[cv.Value(float(t)).Coord()[:2] for t in np.linspace(cv.FirstParameter(),cv.LastParameter(),n)]
    result.append((dashed,pts))
 return result
def plot(s,view,cx,cy,w,h,hidden=False,scale=None,dims=None,color=ink,lw=.38):
 curves=project(s,view,hidden)
 coords=np.array([p for d,ps in curves for p in ps])
 x1,y1=coords.min(0);x2,y2=coords.max(0)
 k=scale or min(w/(x2-x1),h/(y2-y1))
 ox=cx-k*(x2+x1)/2;oy=cy-k*(y2+y1)/2
 def point(x,y):return ox+k*x,oy+k*y
 for d,ps in curves:
  c.setLineWidth(.2 if d else lw);c.setStrokeColor(HexColor(gray if d else color));c.setDash([1.7,.8] if d else [])
  p=c.beginPath();p.moveTo(*point(*ps[0]))
  for xy in ps[1:]:p.lineTo(*point(*xy))
  c.drawPath(p)
 c.setDash([])
 left,bot=point(x1,y1);right,top=point(x2,y2)
 if dims:
  if dims[0]:dim(left,right,bot,-11,dims[0])
  if dims[1]:vdim(bot,top,left, -10,dims[1])
 return point,k,(left,bot,right,top)
def dim(a,b,y,dist,t):
 z=y+dist
 for x,u in ((a,1),(b,-1)):
  line(x,y,x,z+copysign(2,dist),blue,.18)
  for v in (-.6,.6):line(x,z,x+u*2.7,z+v,blue,.28)
 line(a,z,b,z,blue,.22)
 txt((a+b)/2,z+1.4,t,3.8,blue,True,'c')
def vdim(a,b,x,dist,t):
 c.saveState();c.rotate(90);dim(a,b,-x,-dist,t);c.restoreState()
def coord(p,v):
 n,h=v;n=np.array(n)/np.linalg.norm(n);h=np.array(h)/np.linalg.norm(h)
 return np.dot(p,h),np.dot(p,np.cross(n,h))

