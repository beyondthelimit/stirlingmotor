from OCP.gp import gp_Pnt,gp_Dir,gp_Ax1,gp_Ax2,gp_Trsf,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRep import BRep_Tool,BRep_Builder
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED,TopAbs_SOLID
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.TopLoc import TopLoc_Location
from OCP.STEPControl import STEPControl_AsIs,STEPControl_Writer,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from math import *
import json,os,sys,itertools
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def cyl(p,d,l,ax=X):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p),gp_Dir(*ax)),d/2,l).Shape()
def box(x,y,z,a,b,c):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),a,b,c).Shape()
def cut(s,*hs):
 for h in hs:s=BRepAlgoAPI_Cut(s,h).Shape()
 return s
def join(s,*hs):
 for h in hs:s=BRepAlgoAPI_Fuse(s,h).Shape()
 return s
def turn(s,p,a,ax=Y):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(*p),gp_Dir(*ax)),-a)
 return BRepBuilderAPI_Transform(s,t,True).Shape()
def move(s,x,y,z):
 t=gp_Trsf();t.SetTranslation(gp_Vec(x,y,z))
 return BRepBuilderAPI_Transform(s,t,True).Shape()
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False);return [round(q,6) for q in b.CornerMin().Coord()+b.CornerMax().Coord()]
def vol(s):
 g=GProp_GProps();BRepGProp.VolumeProperties_s(s,g);return g.Mass()
def objects(s,k=TopAbs_SOLID):
 e=TopExp_Explorer(s,k)
 while e.More():yield e.Current();e.Next()
def compound(seq):
 b=BRep_Builder();s=TopoDS_Compound();b.MakeCompound(s)
 for h in seq:b.Add(s,h)
 return s
def mesh(s):
 BRepMesh_IncrementalMesh(s,.035,False,.21,True)
 vs=[];fs=[]
 for face in objects(s,TopAbs_FACE):
  f=TopoDS.Face(face);loc=TopLoc_Location();m=BRep_Tool.Triangulation_s(f,loc)
  n=len(vs)//3-1
  for i in range(1,m.NbNodes()+1):vs.extend(round(a,5) for a in m.Node(i).Transformed(loc.Transformation()).Coord())
  for i in range(1,m.NbTriangles()+1):
   a,b,c=m.Triangle(i).Get()
   if f.Orientation()==TopAbs_REVERSED:b,c=c,b
   fs.extend((a+n,b+n,c+n))
 return vs,fs
def read(path):
 r=STEPControl_Reader();assert r.ReadFile(path)==IFSelect_RetDone
 r.TransferRoots();return r.OneShape()
def save(path,s):
 w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs);assert w.Write(path)==IFSelect_RetDone
def assembly(path,items):
 from OCP.STEPCAFControl import STEPCAFControl_Writer
 from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType
 from OCP.TDocStd import TDocStd_Document
 from OCP.TCollection import TCollection_ExtendedString as S
 from OCP.TDataStd import TDataStd_Name
 from OCP.Quantity import Quantity_Color,Quantity_TOC_RGB
 doc=TDocStd_Document(S("BinXCAF")); st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
 root=st.NewShape();TDataStd_Name.Set_s(root,S('G30 Gamma'))
 for i,s in items:
  name,col,mat=spec[i]
  c=[(int(col[j:j+2],16)/255)**2.2 for j in (1,3,5)]
  lab=st.AddShape(next(objects(s)),False)
  label=S(('%02d '%i+name).replace('ä','ae').replace('ü','ue').replace('ö','oe').replace('Ø','D').encode('ascii','replace').decode())
  TDataStd_Name.Set_s(lab,label);ct.SetColor(lab,Quantity_Color(*c,Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
  inst=st.AddComponent(root,lab,TopLoc_Location());TDataStd_Name.Set_s(inst,label)
 st.UpdateAssemblies()
 w=STEPCAFControl_Writer();assert w.Transfer(doc);assert w.Write(path)==IFSelect_RetDone
spec={}
def define(i,name,col,mat):spec[i]=name,'#'+col,mat
al='EN AW-6082 T6';ss='1.4301';br='CuZn39Pb3';steel='1.4034, gehärtet';bronze='CuSn12'
define(1,'Grundplatte','465969',al)
define(2,'Kühlblock','a0b4c1',al)
define(3,'Erhitzer','b38b63','1.4841')
define(4,'Verdrängertopf','dbb481','1.4301')
define(5,'Verdrängerdeckel','c39862',ss)
define(6,'Verdrängerstange','dee7eb','1.4301, kaltgezogen')
define(7,'Führungsbuchse','c89248',bronze)
define(8,'Gabelkopf','c57442',al)
define(9,'Laufbuchse','dba953',br)
define(10,'Arbeitskolben','414449','Feinkorngraphit, dicht')
define(11,'Verdrängerpleuel','ecc27c',br)
define(12,'Arbeitspleuel','ecc27c',br)
define(13,'Gabelbolzen','8796a2',steel)
define(14,'Kolbenbolzen','8796a2',steel)
define(15,'Lagerbock','39777d',al)
define(16,'Schwungrad','b95132',al)
define(17,'Hauptwelle','d2dadb','1.0503, geschliffen')
define(18,'Distanzring','d4aa65',br)
define(19,'Verdrängerkurbel','317b87',al)
define(20,'Arbeitskurbel','317b87',al)
define(21,'Kurbelzapfen','abbcc6',steel)
define(22,'Kanalstopfen','c99955',br)
define(31,'Böhm HB-SPIRI-1','c3c6c6','silber, mit Runddocht')
define(32,'Rillenkugellager 626 offen','8098a7','Wälzlagerstahl 6×19×6')
define(33,'ISO 4762 M4×16','687684','A2-70')
define(34,'ISO 4762 M3×12','687684','A2-70')
define(35,'ISO 4026 M3×12','526272','45H, blank')
def build(a=0):
 items=[]
 def add(i,s):items.append((i,s))
 def hot(x,d,l):return cyl((x,-34,80),d,l)
 def cold(x,d,l):return cyl((x,34,80),d,l)
 base=cut(box(0,-75,0,290,150,10),cyl((42,-34,7),31,5,Z))
 block=box(100,-60,10,26,120,104)
 for y in range(-56,57,8):block=cut(block,box(99,y-2,99,28,4,16))
 # channel
 block=cut(block,cyl((106,-37,85),4,99,Y),cyl((99,-34,85),4,7),cyl((106,34,85),4,10),hot(99,5,14),hot(112,9.04,16),cold(114,24.04,14))
 add(22,cyl((106,50,85),3.98,10,Y))
 heater=cut(join(hot(24,31,72),hot(96,46,4)),hot(25,30,76))
 for y,z in itertools.product((-47.5,-20.5),(66.5,93.5)):
  heater=cut(heater,cyl((95,y,z),3.4,6));block=cut(block,cyl((99,y,z),3,13))
  add(34,join(cyl((93,y,z),5.5,3),cyl((96,y,z),3,12)))
 add(3,heater)
 def foot(s,x,y):
  nonlocal base
  base=cut(base,cyl((x,y,-1),4.5,12,Z),cyl((x,y,-1),8,5.5,Z))
  add(33,join(cyl((x,y,.5),7,4,Z),cyl((x,y,4.5),4,16,Z)))
  return cut(s,cyl((x,y,9),4,16,Z))
 for y in (-48,-16,16,48):block=foot(block,113,y)
 add(2,block)
 add(7,cut(hot(112,9,18),hot(111,4.013,20)))
 add(9,cut(cold(114,24,39),cold(113,16,41)))
 add(31,join(cyl((42,-34,7),30,34,Z),cyl((42,-34,41),4,5,Z)))
 wheel=cut(cyl((216,-7,80),112,14,Y),cyl((216,-8,80),6.04,16,Y))
 for j in range(6):wheel=cut(wheel,cyl((216+34*cos(j*pi/3),-8,80+34*sin(j*pi/3)),32,16,Y))
 add(16,turn(wheel,(216,0,80),a))
 add(17,cyl((216,-31.5,80),6,63,Y))
 for u in (-1,1):
  y=u*34;r,L,ang=(9,62,a+pi/2) if u<0 else (6,80,a)
  px=216+r*cos(ang)-sqrt(L*L-(r*sin(ang))**2)
  ax=(0,u,0)
  def shaft(t,d,l,x=216,z=80):return cyl((x,u*t,z),d,l,ax)
  def spin(s):return turn(s,(216,0,80),ang)
  post=cut(box(201,u*17-5,10,30,10,85),shaft(11,14,12),shaft(16,19.02,8))
  for x in (208,224):post=foot(post,x,u*17)
  add(15,post)
  add(32,cut(shaft(16,19,6),shaft(15,6,8)))
  add(18,cut(shaft(22,9,1.7),shaft(21,6.1,4)))
  add(19 if u<0 else 20,spin(cut(shaft(23.8,30,8),shaft(23,6.012,10),shaft(23,3.04,10,216+r),cyl((200,u*27.8,80),3,16))))
  add(35,spin(cyl((201,u*27.8,80),3,12)))
  add(21,spin(join(shaft(24,3,12.2,216+r),shaft(36.2,6,1.5,216+r))))
  def pin(x,d,l):return cyl((x,y-l/2,80),d,l,Y)
  rod=cut(join(box(px,y-2,76.5,L,4,7),pin(px,7,4),pin(px+L,7,4)),pin(px,3.016,6),pin(px+L,3.016,6))
  add(11 if u<0 else 12,turn(rod,(px,y,80),asin(r*sin(ang)/L)))
  if u<0:
   p=px-118
   add(4,cut(hot(p,28.6,51),hot(p+.2,28.2,52)))
   add(5,cut(join(hot(p+48,8,2.4),hot(p+50.4,28.16,.6),hot(p+51,28.6,1)),hot(p+47,4,6),cyl((p+50,-24,80),.15,3)))
   add(6,hot(p+48,4,64))
   add(8,cut(hot(px-12,12,17),hot(px-13,4.04,7),box(px-5,y-2.2,73,11,4.4,14),pin(px,3.02,16)))
   add(13,pin(px,3,11))
  else:
   add(10,cut(cold(px-14,15.987,20),box(px-5,y-2.2,71,12,4.4,18),pin(px,3.02,19)))
   add(14,pin(px,3,15))
 add(1,base)
 return sorted(items,key=lambda q:q[0])
if __name__=='__main__':
 items=build();data=[];single={}
 for i,s in items:
  assert BRepCheck_Analyzer(s).IsValid() and len(list(objects(s)))==1,i
  single.setdefault(i,s)
  vs,fs=mesh(s);name,col,mat=spec[i];data.append(dict(id='%02d'%i,name=name,color=col,vertices=vs,faces=fs))
 json.dump(data,open('tmp/model.json','w'),separators=(',',':'))
 for i,s in single.items():
  if i<30:save('output/STEP/G30-%02d.step'%i,s)
 assembly('output/STEP/G30-00.step',items)
 print('DONE',len(items))



