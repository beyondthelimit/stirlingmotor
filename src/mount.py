from draw import *
import draw
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.gp import gp_Pln
from reportlab.lib.utils import simpleSplit
import csv
start('Montage');c=draw.c
def page(i,t):
 if i>1:c.showPage()
 head('M %02d'%i,t,'MONTAGE','Maße in mm   /   Ansichten einzeln skaliert   /   Bezugslage am Arbeitszapfen 0°')
def note(x,y,t,w=160):
 txt(x,y,t,3.8,blue,True,mx=w)
def badge(x,y,n):
 c.setFillColor(HexColor(blue));c.circle(x,y,4.4,fill=1,stroke=0)
 txt(x,y-1.25,'%02d'%n,3.7,white,True,'c')
def leader(n,q,x,y):
 line(*q,x,y,blue,.36);c.setFillColor(HexColor(blue));c.circle(*q,.85,fill=1,stroke=0);badge(x,y,n)
def paragraph(x,y,t,width,size=4.05,lh=6.4):
 for s in simpleSplit(t,'R',size,width):
  txt(x,y,s,size);y-=lh
 return y
def group(ids):return compound(s for i,s in parts if i in ids)
page(1,'Einbaulage und Außenmaße')
whole=compound(s for i,s in parts)
p,k,(l,b,r,t)=plot(whole,F,145,184,229,110,dims=('290','136'))
for n,x,z,u,v in [(3,47,94,58,246),(2,113,102,107,246),(16,228,129,247,246),(15,210,47,176,146),(31,39,23,40,151),(1,285,5,275,133),(19,224,78,263,211),(11,182,84,157,233)]:leader(n,p(x,z),u,v)
plot(whole,I,340,187,127,116,lw=.3)
note(286,121,'Räumliche Ansicht aus Richtung +X / −Y / +Z')
p,k,(l,b,r,t)=plot(whole,T,146,69,223,80,dims=(None,'150'))
for n,x,y,u,v in [(9,143,34,136,104),(12,171,34,169,104),(20,216,28,212,105),(8,148,-34,139,32),(17,216,-9,238,53)]:leader(n,p(x,y),u,v)
note(286,101,'Bezugssystem')
paragraph(286,91,'X vom linken Plattenende nach rechts. Y von der Plattenmitte zur Arbeitsseite. Z ab Unterseite nach oben. Der Brenner steht vorn bei Y −34. Beide Zylinderachsen liegen auf Z 80.',118)
note(286,58,'Fester Bauraum    /    290 × 150 × 136')
paragraph(286,48,'Die Betriebsumgebung und der Freiraum zum Löschen liegen außerhalb des Maschinenmaßes. Vor dem Zünden Brenner.md beachten.',118)
page(2,'Axialschnitte durch die Zylinder')
def section(y,ids,xx,zz,k):
 def p(x,z):return xx+k*x,zz+k*(z-80)
 pl=BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(0,y,0),gp_Dir(0,1,0)),-300,300,-300,300).Face()
 for i,s in parts:
  if i not in ids:continue
  cutface=BRepAlgoAPI_Common(s,pl).Shape()
  if not list(objects(cutface,TopAbs_FACE)):continue
  vs,fs=mesh(cutface)
  c.setFillColor(HexColor(spec[i][1]));c.setStrokeColor(HexColor(spec[i][1]));c.setLineWidth(.09)
  path=c.beginPath()
  for j in range(0,len(fs),3):
   for idx,h in enumerate(fs[j:j+3]):
    x,_,z=vs[3*h:3*h+3]
    (path.moveTo if idx==0 else path.lineTo)(*p(x,z))
   path.close()
  c.drawPath(path,stroke=0,fill=1)
  for d,ps in project(cutface,F):
   path=c.beginPath();path.moveTo(*p(*ps[0]))
   for q in ps[1:]:path.lineTo(*p(*q))
   c.setStrokeColor(HexColor(ink));c.setLineWidth(.23);c.drawPath(path)
 line(13,zz,405,zz,gray,.2,[6,1,1,1])
 return p
# Block wird auf den achsnahen Bereich beschnitten
temp=parts
def crop(lo,hi):
 global parts
 parts=[(i,BRepAlgoAPI_Common(s,box(lo,-70,59,hi-lo,140,42)).Shape() if i==2 else s) for i,s in temp]
note(12,249,'D    /    Verdrängerseite bei Y −34    •    Schnittflächen farbig, Block und Pleuel gekürzt')
c.saveState();cp=c.beginPath();cp.rect(12,135,396,106);c.clipPath(cp,stroke=0)
crop(99,127);p=section(-34,[2,3,4,5,6,7,8,11,13],-38,188,2.25);c.restoreState()
for n,x,z,u,v in [(3,38,95.3,36,235),(4,53,94.2,86,227),(5,88,91,137,231),(6,97,80,150,149),(7,121,83,268,237),(8,146,85,299,230),(13,154.66,80,322,153),(11,171,82,371,225),(2,109,66,235,143)]:leader(n,p(x,z),u,v)
parts=temp;line(12,131,408,131,muted)
note(12,122,'A    /    Arbeitsseite bei Y +34    •    Luftkanal 5 über Achse, Querverbindung siehe Blatt 02b')
c.saveState();cp=c.beginPath();cp.rect(12,25,396,91);c.clipPath(cp,stroke=0)
crop(99,127);p=section(34,[2,9,10,12,14],-353,70,3.75);c.restoreState()
parts=temp
for n,x,z,u,v in [(2,108,76,23,37),(9,127,90,168,113),(10,132,81,120,31),(14,142,80,205,30),(12,172,80,310,105)]:leader(n,p(x,z),u,v)
page(3,'Explosionsdarstellung  /  Baugruppen')
def row(seq,y,v,wide):
 # Offset along the horizontal screen axis, align projected bounding box centers
 shapes=[];targets=[];x=0
 h=np.array(v[1],dtype=float);h/=np.linalg.norm(h)
 n=np.array(v[0],dtype=float);n/=np.linalg.norm(n);up=np.cross(n,h)
 for i in seq:
  s=first[i]
  if i==11:s=turn(s,(216-sqrt(62**2-81),-34,80),-asin(9/62))
  b=bounds(s);center=(np.array(b[:3])+b[3:])/2;w=np.dot(abs(h),np.subtract(b[3:],b[:3]))
  x+=w/2
  shapes.append(move(s,*(x*h-center)));targets.append((i,x));x+=w/2+wide
 p,k,(l,b,r,t)=plot(compound(shapes),v,210,y,375,49,lw=.32)
 for j,(i,x) in enumerate(targets):
  a,_=p(x,0);badge(a,y-30,i);line(a,y-25,a,y-22,blue,.28)
def rowtitle(y,t):
 note(12,y,t,375)
rowtitle(249,'A    /    Heißseite und Führung     •     04 bis 06 verschweißen, vor 08 durch 07 führen')
row([34,3,4,5,6,7,8,13,11],214,((.22,-1,.22),(1,.22,0)),11)
line(12,175,408,175,muted)
rowtitle(167,'B    /    Kühlblock und Arbeitsseite     •     22 verschließt den Querkanal, 14 läuft quer durch 10 und 12')
row([22,2,9,10,14,12],132,((.55,-1,.25),(1,.55,0)),86)
line(12,94,408,94,muted)
rowtitle(86,'C    /    Wellenstrang     •     Blick schräg entlang X, Welle 17 und Klemmung 35 siehe M 05')
row([21,19,18,32,15,16,15,32,18,20,21],58,((1,-.28,.25),(.28,1,0)),58)
page(4,'Stückliste  /  42 Einbauteile')
comments=['Brennertasche und acht versenkte Schrauben','15 Kühlnuten, gemeinsamer Luftkanal','Topf mit Anschlussflansch, Wand 0,5','Nahtloser Becher, Wand 0,2','Druckausgleich Ø0,15 offen halten','Polierte Gleitfläche Ø4','Endmaß nach Fügen mit 02 herstellen','Gabel für 11 und Bolzen 13','Nach Einbau auf Ø16 fertigläppen','Passpaar mit 09 kennzeichnen','Achsabstand 62','Achsabstand 80','Ø3 × 11','Ø3 × 15','Lagersitze nach außen','Ø112, sechs Fenster','Ø6 × 63, mit 32 selektieren','Ø9 / 6,1 × 1,70','Radius 9, vorn','Radius 6, hinten','Kopf Ø6, Gleitstelle Ø3','Verschluss Querbohrung','Ø30 × 34, Docht als Hüllmaß zusätzlich 5','Normalspiel CN, offen, leicht geölt','Block und Böcke von unten','Erhitzer am Block','Klemmung der Kurbeln auf 17']
with open('output/Stueckliste.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';')
 for j,i in enumerate([0]+list(sorted(first))):
  name,col,mat=spec.get(i,('','',''))
  row=['Pos.','Stk.','Bezeichnung','Werkstoff / Ausführung','Zuordnung'] if not i else ['%02d'%i,counts[i],name,mat,comments[j-1]]
  w.writerow(row);y=247-7.8*j
  rect(12,y-2.2,396,7.8,ink if not i else (pale if j%2 else white))
  if i:rect(13,y-1,2.4,5.6,col)
  for h,(x,t) in enumerate(zip([18,37,56,159,257],row)):txt(x,y,t,3.85,white if not i else ink,h in (0,2))
txt(12,25,'01–22 Eigenfertigung   /   31–35 Kaufteile   /   Kleb- und Hilfsstoffe siehe M 05–06. Schrauben und Lager als Einbauhüllen, Gewinde als Nennzylinder.',3.45,gray)
exec(Path('src/instructions.py').read_text(encoding='utf8'))
