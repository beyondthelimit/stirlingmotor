from draw import *
import draw
from specs import data
start('Fertigung');c=draw.c
def sidebar(i,rows,s):
 rect(286,28,122,224,pale)
 txt(292,242,'WERKSTOFF',3.2,blue,True);txt(401,242,'MENGE',3.2,blue,True,'r')
 txt(292,232,spec[i][2],4.7,ink,True);txt(401,232,str(counts[i])+' ×',4.7,ink,True,'r')
 line(292,226,402,226,muted)
 txt(292,217,'MASSE  /  FERTIGUNG UND PRÜFUNG',3.4,blue,True)
 for j,row in enumerate(rows):txt(292,207-7*j,row,3.8,ink,mx=110)
 plot(s,I,347,80,87,64,color=blue,lw=.31)
 txt(347,35,'Räumliche Ansicht   /   schematischer Maßstab',3.1,gray,False,'c')
def foot():
 line(12,44,279,44,muted)
 txt(12,36,'Ohne Einzelangabe   •   Maße und Lagen ±0,10 mm, Winkel ±0,5°, Ra 3,2 µm, Kanten entgraten ≤0,1. Gewinde 6H.',3.45,ink)
 txt(12,29,'Strichlinien zeigen verdeckte Kanten. Gewinde im Modell mit Nenn-Ø. Ansichten einzeln skaliert, Maße nicht abgreifen.',3.45,gray)
for i in sorted(data):
 v,w,hx,hy,hz,rows=data[i];s=first[i]
 if i==11:s=turn(s,(216-sqrt(62**2-81),-34,80),-asin(9/62))
 if i==19:s=turn(s,(216,0,80),-pi/2)
 head('G30-%02d'%i,spec[i][0])
 sidebar(i,rows,s);foot()
 views={'F':F,'E':E,'T':T}
 label={'F':'Vorn   /   X · Z','E':'Rechts   /   Y · Z','T':'Oben   /   X · Y'}
 stack=i in [1,8,10,11,12]
 if stack:
  a=(150,189,232,92);b=(150,95,232,48)
  txt(12,246,'01    '+label[v],3.7,blue,True);txt(12,116,'02    '+label[w],3.7,blue,True)
 else:
  a=(103,152,146,153);b=(237,152,73,128)
  txt(12,246,'01    '+label[v],3.7,blue,True);txt(190,246,'02    '+label[w],3.7,blue,True)
 p,k,(x,y,r,t)=plot(s,views[v],*a,True,dims=(hx,hy))
 if i not in (1,2,15):
  line(x-4,(y+t)/2,r+4,(y+t)/2,gray,.18,[6,1,1,1])
 if i in (11,12):
  dim(x+3.5*k,r-3.5*k,t,12,str(62 if i==11 else 80))
 if i==1:
  dim(x,x+42*k,t,9,'42');vdim(y,y+41*k,r,10,'41')
 if i in (8,10):
  dim(x,x+(12 if i==8 else 14)*k,t,9,'12' if i==8 else '14')
 if i in (19,20):
  dim((x+r)/2,(x+r)/2+(9 if i==19 else 6)*k,t,10,'9' if i==19 else '6')
 if i in (2,15):
  vdim(y,y+70*k,r,8,'70')
 if i==2:dim(x+26*k,x+94*k,t,9,'68')
 if i==3:dim(x,r-4*k,t,10,'72')
 q,k2,(l,b,rr,tt)=plot(s,views[w],*b,True,dims=(hz,None) if i in (2,15,16,19,20) else (None,hz))
 if i in [3,4,5,6,7,9,13,14,17,18,21,22]:
  line(l-4,(b+tt)/2,rr+4,(b+tt)/2,gray,.18,[6,1,1,1]);line((l+rr)/2,b-4,(l+rr)/2,tt+4,gray,.18,[6,1,1,1])
 c.showPage()
 if i==2:
  head('G30-02b','Kühlblock  /  Überströmkanal')
  sidebar(i,['Nullpunkte wie Blatt 02. Gaswege auf Z75 ±0,05.',
  'Von Y120 bei X6 parallel Y Ø4 +0,02/0,',
  '97 tief bis Y23. Bohrungsende flach.',
  'Von X0 bei Y26 Ø4 parallel X, Tiefe 6 bis Mitte.',
  'Ab Grund des A-Sitzes X14 bei Y94 parallel X',
  'Ø4 nach links, 8 tief bis X6. Alle Enden flach.',
  'Tiefen ±0,10. Kanalmitten ±0,05. Innen Ra 3,2.',
  'Verschneidungen gratfrei, frei durchblasen.',
  'Sitze Ra 1,6. Flanschfläche eben 0,01, Ra 0,8.',
  'Fuß Ra 1,6, eben 0,02. Rechtwinkligkeit der',
  'Flanschfläche zum Fuß 0,02 auf 100.',
  '22 bei Y120 bündig, erst nach Reinigung fügen.'],s)
  foot()
  txt(12,244,'Schnitt bei Z75   /   Blick von oben, +Y nach rechts, +X nach unten',3.8,blue,True)
  half=cut(s,box(95,-65,85,40,130,45))
  q,k,(l,b,r,t)=plot(half,(Z,Y),148,186,223,85,False,dims=('120','26'))
  dim(l+26*k,l+94*k,t,12,'68')
  vdim(t-6*k,t,r,10,'6')
  txt(12,126,'Ansicht von links   /   +Y nach links',3.8,blue,True)
  plot(s,L,150,90,160,77,False)
  c.showPage()
c.save()
