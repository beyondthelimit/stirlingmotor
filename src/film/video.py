from model import *
import skia as sk
from functools import lru_cache
import sys,time,bisect
T,subs=json.loads((folder/'times.json').read_text())
FPS=30
white=0xf5f8fa;gray=0xb0c3d0;light=0x7895aa;muted=0x426279
gold=0xffac60;hot=0xff7746;mint=0x61e6d3;blue=0x62c5ff;ink=0x0b1621
def clamp(x):return max(0,min(1,x))
def ease(x):
 x=clamp(x);return x*x*(3-2*x)
def ramp(x,a,b):return ease((x-a)/(b-a))
def color(k,alpha=1):return (int(255*clamp(alpha))<<24)|k
def pen(k,a=1,w=0):
 p=sk.Paint(AntiAlias=True,Color=color(k,a))
 if w:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(sk.Paint.kRound_Cap)
 return p
def rect(x,y,w,h,k,r=0,a=1,s=0):
 c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,pen(k,a,s))
def grad(x,y,w,h,k,l,r=0,horiz=False):
 p=pen(k);p.setShader(sk.GradientShader.MakeLinear([(x,y),(x+w,y) if horiz else (x,y+h)],[color(k),color(l)]))
 c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,p)
def dot(x,y,r,k,a=1,s=0):c.drawCircle(x,y,r,pen(k,a,s))
def line(x,y,X,Y,k,w=2,a=1):c.drawLine(x,y,X,Y,pen(k,a,w))
def arrow(x,y,X,Y,k,w=4,a=1,h=12):
 t=atan2(Y-y,X-x)
 line(x,y,X,Y,k,w,a)
 for f in [-.62,.62]:line(X,Y,X-h*cos(t+f),Y-h*sin(t+f),k,w,a)
def glow(x,y,r,k,a=1):
 p=pen(k);p.setShader(sk.GradientShader.MakeRadial((x,y),r,[color(k,a),color(k,0)]))
 c.drawCircle(x,y,r,p)
@lru_cache(None)
def font(size,f):
 ft=sk.Typeface.MakeFromFile('C:/Windows/Fonts/'+['segoeui','segoeuib','CascadiaMono','seguisb'][f]+'.ttf')
 ff=sk.Font(ft,size);ff.setSubpixel(True);ff.setEdging(sk.Font.Edging.kAntiAlias);return ff
def txt(x,y,text,size=32,k=white,f=0,anchor=0,a=1,limit=0):
 ff=font(size,f)
 width=ff.measureText(text)
 if limit and width>limit+1:raise ValueError((text,width,limit))
 c.drawString(text,x-width*anchor,y,ff,pen(k,a))
def label(target,x,y,text,k=white,anc=0):
 X,Y=target
 ff=font(30,3);w=ff.measureText(text)
 left=x-w*anc
 mx=max(left,min(left+w,X))
 by=y+13 if Y>y else y-34
 line(X,Y,mx,by,k,2,.8);line(left,by,left+w,by,k,2)
 dot(X,Y,10,ink,.85);dot(X,Y,6,k)
 txt(x,y,text,30,k,3,anc)
def wheel(x,y,r,theta,k):
 dot(x,y,r,k,.95,3)
 for i in range(6):
  b=i*pi/3+theta;dot(x+cos(b)*r*.60,y-sin(b)*r*.60,r*.145,k)
 dot(x,y,r*.12,k)
def setup(img):
 global c,surface
 surface=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(1920,1080),img)
 c=surface.getCanvas()
bg=np.zeros((1080,1920,4),np.uint8)
setup(bg)
grad(0,0,1920,1080,0x0b1724,0x08131e)
glow(1300,470,1130,0x305674,.60)
for y in range(18,1080,44):
 for x in range(18,1920,44):
  dot(x,y,1.25,0x8db8ce,.125*clamp((x-180)/670))
def bar(i,t):
 accent=mint if i>=6 else gold
 wheel(111,84,24,t*.35,accent)
 txt(156,97,'G 30',36,white,1)
 line(262,65,262,103,muted)
 txt(296,94,('GAMMA-STIRLINGMOTOR' if i==0 else 'FUNKTION' if i<6 else 'MONTAGE' if i<13 else 'KALTPRÜFUNG'),27,accent,2)
 txt(1830,93,('PROTOTYP   /   STAND A' if i in (0,13) else ('SCHRITT  %02d / 07'%(i-5) if i>=6 else 'PRINZIPSCHEMA' if i in (2,3,4) else '3D-MODELL')),25,gray,2,1)
 y=1016;line(92,y,1828,y,muted,3,.6)
 line(92,y,92+1736*t/T[-1],y,accent,4)
 for t0 in [T[6],T[13]]:rect(92+1736*t0/T[-1]-2,y-6,4,12,gray)
def intro(i,u):
 x=94;y=399+18*(1-ramp(u,0,.18))
 txt(x,y,'Gamma-',88,white,1)
 txt(x,y+100,'Stirlingmotor',88,white,1)
 rect(x,y+157,76,6,gold,2)
 txt(x,y+231,'Wie aus Wärme eine',44,gray,0)
 txt(x,y+288,'Drehbewegung wird',44,gray,0)
def side(tag,heading,rows,foot='',accent=mint):
 txt(94,267,tag,27,accent,2)
 y=363
 for s in heading.split('|'):
  txt(90,y,s,70,white,1,limit=715);y+=80
 y+=6
 for j,row in enumerate(rows):
  y+=57
  for s in row.split('|'):
   txt(94,y,s,36,gray,0,limit=666)
   y+=47
  y-=28
 if foot:
  rect(94,870,66,5,accent,2)
  txt(94,934,foot,29,accent,3,limit=800)
def heading(h,sub):
 txt(90,208,h,62,white,1)
 txt(94,271,sub,35,gray)
def schema(i,u,t):
 heads=[('Luft zur heißen Seite','Der Verdränger bewegt sich nach rechts. Die Luft strömt außen an ihm vorbei.'),
 ('Die Luft dehnt sich aus','Der Druck wirkt durch den Kanal auf den Arbeitskolben und schiebt ihn nach rechts.'),
 ('Die Luft kühlt ab','Der Druck sinkt. Zum Verdichten der kühleren Luft ist weniger Arbeit nötig.')]
 heading(*heads[i-2])
 # Two linked crank mechanisms, unfolded into parallel rows
 a=pi*([.5+.69*u,1.19+.81*u,2+u][i-2])
 def linkage(y,r,L,b):
  px=1580+r*cos(b);py=y-r*sin(b);x=px-sqrt(L*L-(r*sin(b))**2)
  return x,px,py
 pin,dx,dy=linkage(500,97,490,a+pi/2)
 d=pin-395
 axle,wx,wy=linkage(822,65,518,a)
 w=axle-57
 # air transfer passage and cylinders
 line(892,500,892,822,0xb6ccd8,53)
 line(892,500,892,822,0x206798,33)
 grad(170,387,802,226,0xe6eaf0,0x798fa5,22)
 grad(180,397,782,206,0x9b391c,0x174e76,14,True)
 glow(238,500,242,hot,.3);glow(900,510,192,blue,.25)
 rect(180,398,21,204,hot,8)
 for x in range(833,973,23):
  rect(x,359,10,30,blue,3);rect(x,611,10,25,blue,3)
 rect(876,580,32,55,0x206798)
 grad(854,746,349,152,0xdbe5e8,0x718ea3,10)
 rect(866,757,338,130,0x206798,5);rect(876,739,32,26,0x206798)
 # temperature and airflow
 txt(169,358,'Heiß',32,gold,1);txt(820,338,'Kalt',32,blue,1)
 for yy in (413,586):
  for j in range(8):
   xx=236+(j*80+185*sin(a))%640
   right=cos(a)>0
   col=gold if xx<528 else 0xb9ecff
   arrow(xx+(-15 if right else 15),yy,xx+(15 if right else -15),yy,col,3,min(1,abs(cos(a))*4),9)
 for j in range(40):
  x=215+(j*113+52*sin(a))%696;y=433+(j*53)%136
  dot(x,y,4,gold if x<555 else blue,.75)
 for j in range(4):
  yy=617+(j*34+62*cos(a))%136
  dot(892,yy,5,0xc0eaff,.88)
 # piston and displacer
 grad(d-352,430,424,140,0xe1e7eb,0x8da1b1,10)
 rect(d-348,435,415,130,0xe9f1f3,8,.95,2)
 txt(d-142,512,'Verdränger',34,ink,1,.5)
 grad(d+71,487,pin+8-(d+71),26,0xe2e8eb,0x91abbc,4)
 grad(937,470,61,60,0xe8c07a,0xac6a39,4)
 rect(w+100,757,1205-w-100,130,0x132739)
 grad(w-33,757,155,130,0x526378,0x263244,4)
 rect(w-33,757,155,130,gray,5,1,3)
 txt(801,835,'Arbeitskolben',33,white,3,1)
 line(819,822,w-17,822,white,2);dot(w-17,822,6,white)
 txt(834,691,'Kanal',30,blue,3,1)
 line(846,680,875,680,blue)
 for y,p,px,py,rad,col in [(500,pin,dx,dy,97,gold),(822,axle,wx,wy,65,mint)]:
  dot(1580,y,128,0x192f41)
  dot(1580,y,128,0x587488,1,3)
  dot(1580,y,rad,muted,1,2)
  line(1580,y,px,py,col,33)
  dot(1580,y,13,ink)
  line(p,y,px,py,ink,33)
  line(p,y,px,py,0xa9bbc6,27)
  for xx,yy in ((p,y),(px,py)):
   dot(xx,yy,19,col);dot(xx,yy,10,ink)
 direction=1 if i!=4 else -1
 if i==2:
  arrow(d-202,671,d-77,671,gold,6,1,18)
  txt(530,733,'Ringspalt',30,gold,3,1)
  line(502,695,d-285,585,gold,2);dot(d-285,585,5,gold)
 else:
  arrow(w-18,941,w-18+direction*128,941,mint,6,1,18)
  if i==4 and u<.55:arrow(d-60,668,d-186,668,blue,6,1,18)
 txt(1826,986,'Kurbeln getrennt dargestellt',24,gray,0,1)
def glide(i,u):
 # Vertical test, before rod assembly
 side('POS. 09  /  10','Gleit- und|Dichtprobe',['Buchsen nach dem Aushärten|auf Endmaß bringen.','Kolben trocken einsetzen und|beide Fallzeiten vergleichen.'],'Durchmesserspiel bei 20 °C   10–16 µm')
 t=max(0,(u-.38)*1.48)
 for j,x in enumerate((1034,1530)):
  yy=340+(245*clamp(t*2.7)**2 if j==0 else 110*(1-exp(-t*3)))
  txt(x,225,['Kanal offen','Kanal geschlossen'][j],35,[gray,mint][j],3,.5)
  rect(x-108,300,216,458,0x0b1c2a,4)
  for s in (-1,1):
   grad(x+105*s-19,295,38,461,0xeabe79,0x9b592d,4,True)
   rect(x+105*s-19,740,38,20,0xd9a665,2)
   rect(x-124 if s<0 else x+25,746,99,29,0xa1b6c4)
  if j:rect(x-25,746,50,29,mint)
  height=746-yy-140
  rect(x-86,yy+140,172,height,blue,0,(.12+.30*t if j else .13))
  for m in range(25 if j else int(25*clamp(1-2.7*t))):
   dot(x-76+(m*43)%149,yy+146+((m*67+m*m*9)%103)/103*(height-12),4,blue,.8)
  grad(x-85,yy,170,140,0x8496a7,0x303f51,4,True)
  rect(x-85,yy,170,140,0xbfced7,5,1,2)
  if not j:arrow(x,782,x,850,blue,4)
  else:arrow(x,yy+220,x,yy+159,mint,4)
  txt(x,918,['Freier Fallweg','Luftpolster'][j],32,[gray,mint][j],3,.5)
 txt(1826,965,'Schematischer Vergleich',24,light,0,1)
def phase(u):
 side('POS. 19  /  20  /  35','Kurbeln|ausrichten',['Kurbeln aufschieben und|0,15–0,25 mm Axialspiel|einstellen.','Winkel prüfen und Kurbeln|mit den Schrauben sichern.'],'Vorlauf des Verdrängers   90° ± 1°')
 x,y=1290,566
 for r in (319,229,153):dot(x,y,r,muted,.85,2)
 for j in range(72):
  a=j*pi/36;r=300 if j%3==0 else 311
  line(x+r*cos(a),y+r*sin(a),x+319*cos(a),y+319*sin(a),light,2)
 line(x-341,y,x+340,y,muted);line(x,y-335,x,y+340,muted)
 for j,dx,dy,k,b in [(0,153,0,mint,.09),(1,0,-229,gold,.34)]:
  f=ramp(u,b,b+.14)
  if f>0:
   line(x,y,x+dx*f,y+dy*f,k,21)
   dot(x+dx*f,y+dy*f,22,k)
   dot(x+dx*f,y+dy*f,10,ink)
   if not j:
    txt(x+19,y+103,'Hinten',32,k,1,.5,f);txt(x+19,y+146,'Arbeitskolben',31,white,0,.5,f)
   else:
    txt(x-45,y-210,'Vorn',32,k,1,1,f);txt(x-45,y-168,'Verdränger',31,white,0,1,f)
 dot(x,y,22,white);dot(x,y,13,ink)
 f=ramp(u,.53,.73)
 if f>0:
  c.drawArc(sk.Rect.MakeXYWH(x-179,y-179,358,358),0,-90*f,False,pen(white,1,4))
  txt(x+78,y-67,'90°',45,white,1,.5,f)
 txt(x,960,'Blick von vorn   ·   gemeinsame Wellenachse',29,gray,3,.5)
def scene(i,u,t,img):
 def draw(*args,**kwargs):return motor.draw(img,*args,**kwargs)
 if i==0:
  intro(i,u)
  draw(allparts,(145,0,66),.69-.49*u,.36-.17*u,3.32+.33*u,(1282,555),t*2.15)
 if i==1:
  heading('Wärme von außen','Zwischen Erhitzer und Kühlblock entsteht ein Temperaturunterschied.')
  p=draw(allparts,(145,0,62),.095+.23*u,.14,4.06,(1010,657),u*2*pi)
  label(p(39,-34,86),349,388,'Erhitzer',gold,.5)
  label(p(115,0,109),865,355,'Kühlblock',blue,.5)
  label(p(41,-46,27),211,844,'Brenner',white,0)
  x,y=p(42,-34,51)
  glow(x,y,95,hot,.45+.13*sin(t*4))
  for j in [-1,0,1]:
   arrow(x+18*j,y+18,x+18*j,y-13-5*sin(t*6+j),gold,4,1,9)
 if 2<=i<=4:schema(i,u,t)
 if i==5:
  side('KRAFTÜBERTRAGUNG','Vom Hub zur|Drehung',['Das Pleuel überträgt die Kraft|auf die Kurbel.','Das Schwungrad gibt die|gespeicherte Energie wieder ab.'],'Arbeitskolben   12 mm Hub',gold)
  # view from the rear, focus on the power train
  p=draw({9,10,12,14,16,17,18,19,20,21,35},(188,18,80),pi-.64+.38*u,.32-.22*u,5.55,(1270,545),u*4*pi+.3)
  label(p(219,8,132),1025,177,'Schwungrad',gold,.5)
  label(p(209,29,76),1008,936,'Kurbel',mint,.5)
  a=u*4*pi+.3
  label(p(175,34,80+3*sin(a)),1627,831,'Pleuel',white,.5)
 if i==6:
  side('POS. 02  /  07  /  09  /  22','Kühlblock|vorbereiten',['Teile reinigen und zuerst|trocken zusammenstecken.','Stopfen und beide Buchsen|in ihre Sitze kleben.'],'Luftkanal frei halten')
  def move(k,s,m):
   if k==22:return (0,26*(1-ramp(u,.4,.61)),0)
   if k in (7,9):return (39*(1-ramp(u,.53,.82)),0,0)
   return (0,0,0)
  p=draw({2,7,9,22},(127,0,60),1.01-.32*u,.43+.07*u,5.45,(1240,544),move=move)
  label(p(108,60+move(22,0,0)[1],85),1740,178,'Stopfen',gold,.5)
  label(p(144+move(9,0,0)[0],36,92),1810,441,'Laufbuchse',gold,1)
  label(p(130+move(7,0,0)[0],-34,80),1500,949,'Führungsbuchse',gold,.5)
 if i==7:glide(i,u)
 if i==8:
  side('POS. 03–08  /  34','Verdränger|einsetzen',['Stange von links durch die|Führungsbuchse schieben.','Gabelkopf befestigen, Erhitzer|zentrieren und abdichten.'],'Flansch über Kreuz anziehen')
  def move(k,s,m):
   if k in (4,5,6):return (-48*(1-ramp(u,.06,.36)),0,0)
   if k==8:return (25*(1-ramp(u,.34,.50)),0,0)
   if k==3:return (-79*(1-ramp(u,.565,.775)),0,0) if u>.53 else None
   if k==34:
    j=(0 if m[1]<-34 else 1)+(2 if (m[1]+34)*(m[2]-80)>0 else 0)
    return (-32*(1-ramp(u,.76+j*.045,.835+j*.045)),0,0) if u>.75 else None
   return (0,0,0)
  p=draw({2,3,4,5,6,7,8,9,22,34},(79,-9,65),-.14-.48*u,.31+.09*u,4.6,(1296,554),move=move)
  if u<.53:
   label(p(58+move(4,0,0)[0],-34,92),924,240,'Verdränger',gold,.5)
   label(p(152+move(8,0,0)[0],-35,85),1820,315,'Gabelkopf',gold,1)
  else:label(p(49+move(3,0,0)[0],-34,94),884,235,'Erhitzer',gold,.5)
 if i==9:
  side('POS. 10–14','Pleuel und|Kolben',['Bolzen einsetzen und sichern.|Die Gelenke bleiben beweglich.','Erst nach dem Aushärten den|Arbeitskolben einschieben.'],'Geschlossene Stirnseite voran')
  def move(k,s,m):
   if k in (10,12,14):dx=39*(1-ramp(u,.54,.88))
   else:dx=0
   if k in (11,12):dx+=14*(1-ramp(u,.03,.20))
   return (dx,(1 if k==14 else -1)*29*(1-ramp(u,.18,.38)) if k in (13,14) else 0,0)
  p=draw({2,3,4,5,6,7,8,9,10,11,12,13,14,22,34},(144,0,73),.16-u*.22,1.12-.24*u,4.4,(1239,539),move=move)
  label(p(138+move(10,0,0)[0],34,86) if u<.73 else p(142,34,91),1530,180,'Arbeitskolben' if u<.73 else 'Laufbuchse',mint,.5)
  label(p(178, -34,85),1680,915,'Verdrängerpleuel',gold,.5)
 if i==10:
  side('POS. 15–18  /  32','Schwungrad|und Lager',['Rad mittig auf der Welle|befestigen und auswuchten.','Lagerböcke und Distanzringe|von beiden Seiten aufschieben.'],'Lagersitze nach außen')
  def move(k,s,m):
   if k in (15,32):return (0,s*51*(1-ramp(u,.46,.74)),0) if u>.39 else None
   if k==18:return (0,s*61*(1-ramp(u,.68,.9)),0) if u>.57 else None
   return (0,0,0)
  p=draw({15,16,17,18,32},(216,0,76),.35+.8*ramp(u,0,.68)-.42*ramp(u,.73,1),.29,5.25,(1294,554),u*7 if u<.4 else 2.8,move)
  if u<=.39:label(p(216,-31,80),1612,865,'Hauptwelle',white,.5)
  else:
   label(p(222,-19+move(15,-1,0)[1],45),902,931,'Lagerbock',mint,.5)
   if u>.57:label(p(216,-23+move(18,-1,0)[1],84),880,237,'Distanzring',gold,.5)
 if i==11:phase(u)
 if i==12:
  side('POS. 01  /  21  /  33','Baugruppen|ausrichten',['Zapfen trocken einsetzen und|die Flucht prüfen.','Von unten festschrauben und|erst dann die Zapfen sichern.'],'Kein Klebstoff am Pleuelauge')
  def move(k,s,m):
   if k==1:return (0,0,-36*(1-ramp(u,.02,.22)))
   if k==33:return (0,0,-36*(1-ramp(u,.34,.54))) if u>.26 else None
   if k==21:return (0,s*29*(1-ramp(u,.18,.32)+ramp(u,.54,.68)-ramp(u,.7,.84)),0)
   return (0,0,0)
  p=draw(allparts-{31},(146,0,60),.32+.49*u,.44-.29*sin(pi*u),3.29,(1290,536),0,move)
  label(p(216,-37+move(21,-1,0)[1],89),1691,206,'Kurbelzapfen',mint,.5)
  if .27<u<.57:label(p(113,-48,move(33,0,0)[2]+4),1102,924,'Schrauben von unten',white,.5)
 if i==13:
  side('ABSCHLUSS','Freien Lauf|prüfen',['Ohne Brenner mehrere volle|Umdrehungen von Hand drehen.','Auf Schleifen, Schwergang und|eine stabile Phasenlage achten.'],'',mint)
  a=6*pi*ramp(u,0,.78)
  draw(allparts-{31},(145,0,64),.8-.49*u,.48-.29*u,3.21,(1290,527),a)
  f=ramp(u,.53,.68)
  rect(94,865,7,81,gold,2,f)
  txt(126,892,'Heißbetrieb noch nicht freigegeben',34,gold,1,0,f)
  txt(126,943,'Montageblatt M 07 und Brennerhinweise beachten.',29,white,0,0,f)
def frame(t):
 i=max(0,min(13,bisect.bisect_right(T,t)-1));u=(t-T[i])/(T[i+1]-T[i])
 img=bg.copy();setup(img)
 scene(i,u,t,img);bar(i,t)
 fade=ramp(t,T[-1]-.57,T[-1])
 if fade>0:rect(0,0,1920,1080,ink,a=fade)
 return img
def previews():
 from PIL import Image
 for i in range(14):
  for u in ([.27,.72] if i in (2,3,4,6,8,9,10,12,13) else [.75]):
   arr=frame(T[i]+(T[i+1]-T[i])*u)
   Image.fromarray(arr[:,:,2::-1]).resize((960,540)).save(folder/f's{i}-{int(u*10)}.png')
if __name__=='__main__':previews()
