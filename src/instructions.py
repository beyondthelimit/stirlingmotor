page(5,'Wellenstrang und Phasenlage')
note(12,247,'Teilschnitt bei X216   /   Y von links nach rechts, Z nach oben')
# long section across both bearings
v=E
cropbox=box(136,-70,59,80,140,42)
c.saveState();cp=c.beginPath();cp.rect(12,110,259,127);c.clipPath(cp,stroke=0)
s=compound(BRepAlgoAPI_Common(h,cropbox).Shape() for i,h in parts if i in (15,16,17,18,19,20,21,32,35))
p,k,(l,b,r,t)=plot(s,E,140,171,242,122,True)
c.restoreState()
# -X, +Y leads to downward Z. mirror via +X and other half in final drawing
for n,y,z,u,v in [(19,-27,87,32,234),(32,-19,86,72,232),(15,-14,69,81,112),(16,0,91,157,232),(18,23,84,193,229),(17,9,80,187,115),(20,28,72,238,116),(21,-36,89,17,217)]:
 leader(n,p(y,z),u,v)
note(12,94,'Einbaumaße ab Mittelebene Y0')
paragraph(12,84,'16 mittig ±0,05 auf 17. Bockmitten Y ±17. Außenseiten der Lager bei ±22. Distanzringe bis ±23,70. Kurbeln von ±23,80 bis ±31,80. Pleuelmitten bei ±34. Zapfenköpfe innen bei ±36,20. Wellenenden bei ±31,50. Die Maße gelten für die axial zentrierte Welle.',248)
paragraph(12,57,'Böcke gemeinsam mit der Welle ausrichten. Axialspiel mit Messuhr prüfen. Ziel 0,15 bis 0,25 insgesamt. Keine Vorspannung der Lager. Die Ringspalte am Pleuel mittig auf je 0,20 einstellen. Schrauben 35 radial zugänglich halten und Lage mit Kontrollstrich markieren.',248)
rect(277,27,131,222,pale)
note(284,238,'Blick von vorn   /   Richtung +Y')
def circ(x,y,r,col,w):
 c.setDash([]);c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.circle(x,y,r,stroke=1,fill=0)
cx=342;cy=181
circ(cx,cy,42,ink,.45);circ(cx,cy,8.4,gray,.4)
line(cx-47,cy,cx+47,cy,gray,.2,[3,1]);line(cx,cy-47,cx,cy+47,gray,.2,[3,1])
for x,y,n in [(cx,cy+25.2,19),(cx+16.8,cy,20)]:
 line(cx,cy,x,y,blue,.8);badge(x,y,n)
line(cx,cy-42,cx,cy-9,red,1.3);badge(cx,cy-29,35)
c.setStrokeColor(HexColor(red));c.setLineWidth(.6);c.arc(cx-32,cy-32,cx+32,cy+32,5,80)
line(cx+3,cy+32,cx+8,cy+34,red,.6);line(cx+3,cy+32,cx+8,cy+29,red,.6)
txt(cx+13,cy+15,'90°',4.6,red,True)
txt(342,125,'Beide Zapfen in derselben Blickrichtung',3.65,blue,True,'c')
paragraph(285,114,'20 hinten waagerecht nach rechts, 19 vorn nach oben. Der Verdränger eilt 90° ±1° voraus. Die Schrauben 35 liegen gegenüber dem jeweiligen Zapfen. Gezeigt ist die vordere Schraube.',113)
paragraph(285,73,'Von vorn gegen den Uhrzeigersinn anschieben. Bei 90° steht der Verdränger links, bei 270° rechts. Zum Justieren die kalte Welle drehen, bis der Schlüssel von oben ansetzt. Anschließend die Phase erneut prüfen.',113)
def cols(num,title,groups):
 page(num,title)
 for j,seq in enumerate(groups):
  x=12+j*201;y=248
  for h,tx in seq:
   rect(x,y-3,193,10,pale);txt(x+4,y,h,4.2,blue,True)
   y=paragraph(x+4,y-12,tx,185,4.05,6.1)-10
  print(num,j,'bottom',y)
  assert y>11
cols(6,'Montagefolge und Fügestellen',[
[('01    Vorbereiten und paaren','Alle Maße bei 20 °C prüfen. Grat, Schleifmittel und Späne vollständig entfernen. Vor dem Fügen alle Teile trocken stecken. Lager 32 auf Welle 17 selektieren. Gleitflächen abdecken. Klebverbindungen mit Probestücken auf Halt und Temperaturbeständigkeit prüfen. Die Gewinde im STEP sind vereinfacht. Für nutzbare Tiefen gelten die Fertigungsblätter.'),
('02    Kühlblock und Luftweg','Gasweg von beiden Seiten prüfen. Stopfen 22, Buchsen 07 und 09 bis zum Anschlag mit LOCTITE 648 fügen. Stoff nur im zylindrischen Sitz dosieren. Zum Zentrieren geschliffenen Dorn einsetzen, Übertritt in Bohrungen vermeiden. Nach voller Aushärtung 07 und 09 auf Endmaß bringen. Reinigen und Durchgang prüfen. Jetzt Gleit- und Dichtprobe nach M 07 durchführen.'),
('03    Verdränger und Erhitzer','06 am linken Bund von 05 bündig einsetzen, umlaufend lasern. 04 bis zum Anschlag auf 05 setzen und Umfangsnaht lasern. Öffnung Ø0,15 prüfen. Die Stange von links durch 07 schieben. 08 bis Anschlag auf das freie Ende fügen, Bolzenachse parallel Y. Maß von Topfboden bis Bolzenmitte 118 ±0,10. Flansch 03 zentrisch zu 07 auf ≤0,10 radial ausrichten, sehr dünn mit LOCTITE 518 abdichten und mit 34 über Kreuz anziehen. Vor Aushärtung über den ganzen Hub prüfen.'),
('04    Pleuel und Kolben','11 mit 13 an 08, 12 mit 14 an 10 montieren. Bolzenenden mittig zurücksetzen. 13 in den äußeren Wangen mit 648 sichern. Bei 14 an beiden Enden winzige Punkte temperaturfesten 2K-Epoxids in die Vertiefungen setzen. Haftung auf Graphit vorab bemustern. Nichts darf überstehen oder ins Auge laufen. Nach Aushärtung 10 von rechts mit der geschlossenen Stirn voran in 09 einsetzen.')],
[('05    Schwungrad und Lager','16 auf 17 mit 648 in Vorrichtung mittig fügen, aushärten und statisch wuchten. Außenringe 32 in 15 sparsam mit 648 fixieren. Keinen Klebstoff an Käfig, Innenring oder Laufbahn bringen. Böcke mit Sitzen nach außen von beiden Seiten auf 17 schieben. Mit 33 von unten lose auf 01 setzen. 18 aufschieben. Rad muss frei laufen.'),
('06    Welle und Block ausrichten','Kurbeln ohne Zapfen von außen auf die Welle schieben. Axialspiel und Phasenlage nach M 05 einstellen. 35 mit Innensechskant festsetzen. Pleuelenden von oben auf Höhe der Kurbelbohrungen führen und Block mit 33 von unten lose befestigen. Zuerst mit trockenen Zapfen 21 probieren. Böcke und Block fluchtend und ohne Seitendruck ausrichten. 33 festziehen. Alle Stellungen prüfen.'),
('07    Zapfen zuletzt sichern','21 einzeln wieder ziehen. 648 sparsam nur innen in die Kurbelbohrung geben. 21 trocken von außen durch das Auge in die Kurbel einsetzen, 7,80 tief. Köpfe außen. Mit abziehbarer Lehre 4,40 Abstand unter Kopf halten. Kein Klebstoff am Pleuel. Vollständig aushärten lassen. Die Pleuel sind jetzt gefangen. Kurbeln und Welle markieren, Freigang und festen Sitz prüfen.'),
('08    Prozessgrenzen','648 auch für 06 in 08. Herstellerdatenblätter einschließlich Oberflächenvorbereitung, Aktivierung, Aushärtung und Arbeitsschutz beachten. Das Epoxid für 14 muss das Werkstoffpaar Stahl / Graphit bei der gemessenen Einsatztemperatur sicher halten. Vor Wärmebetrieb Spaltfüllung, Temperaturgrenzen und Probefügungen freigeben. Bei wanderndem Bolzen, loser Nabe oder unbekannter Klebfestigkeit nicht betreiben.')]])
cols(7,'Abnahme und Probelauf',[
[('01    Arbeitskolben individuell einpassen','09 und 10 auf 20 °C angleichen. Innenmaß und Außenmaß auf drei Ebenen in zwei Richtungen messen. Die geschlitzte Zone druckfrei prüfen. Überall 0,010 bis 0,016 Durchmesserspiel einhalten. Bei zu engem Sitz nur den Kolben in kleinen Schritten nachläppen, erneut reinigen und messen. Bei Übermaß des Spiels neu paaren. Keine Kolbenringe.'),
('02    Gleit- und Dichtprobe','Vor Anbau der Pleuel die trockene Paarung senkrecht mit Auffangschutz prüfen. Bei offenem Kanal muss der Kolben unter Eigengewicht gleichmäßig gleiten. Zur Gegenprobe den Kanal am Block reversibel abdichten. Der Kolben soll auf dem Luftpolster deutlich langsamer absinken und bei leichtem Druck zurückfedern. Verhalten und Fallzeiten protokollieren. Bei fehlendem Unterschied Sitz, Graphitporen und Fugen prüfen. Keine Druckluftprobe.'),
('03    Kalter Lauf','Arbeitsbahn trocken lassen. Wälzlager und Pleuelaugen nur minimal mit dünnflüssigem Feinmechaniköl benetzen. Überschuss abwischen. 06/07 sauber und trocken prüfen. Rad langsam durch mehrere volle Umdrehungen führen. Engstellen, Seitendruck, Axialspiel, Schlag und Schleifspuren prüfen. Die Phasenstellung darf sich unter Handlast nicht verschieben.'),
('04    Vor der Flamme','Brenner.md vollständig lesen. Bei unklarer Füllgrenze, Löschmethode, Einbaufreigabe oder Temperaturgrenze des Lieferteils bleibt der Heißtest gesperrt. Entnahme und Löschen kalt üben. Feste, nicht brennbare Unterlage, Auffangwanne, Lüftung und geeignete Löschmittel sicherstellen. Offene Mechanik und Flamme gegen unbeabsichtigten Zugriff abschirmen.')],
[('05    Erprobung unter Aufsicht','Erst nach erfolgreicher Kaltprobe kurze überwachte Wärmeversuche durchführen. Temperatur an Brenner, Platte, Block und Flansch verfolgen. Bei Leckage, auffälliger Erwärmung, Lagergeräuschen, Wandern oder Stillstand Versuch sofort sicher beenden. Herstellergrenzen einhalten. Nur entnommen und kalt nach Anleitung befüllen, nie nachfüllen. Keine Justage am heißen Motor.'),
('06    Prüfkriterium für eine Füllung','Aufwärmzeit getrennt erfassen. Am freien Radumfang einmal kurz gegen den Uhrzeigersinn anschieben, von vorn gesehen. Finger von Fenstern und Kurbeln fernhalten. Ab Loslassen mindestens 15 Minuten ununterbrochen mit Wärmezufuhr ohne Last und weiteren Anschub laufen lassen. Danach nach Brenneranleitung löschen und vollständig abkühlen lassen.'),
('07    Ergebnis bewerten','Schwergang schon kalt deutet auf Flucht, Verspannung oder enge Paarung hin. Bei freier Mechanik ohne Anlauf zuerst Drehsinn, Phase, Luftweg und Dichtung prüfen. Fällt die Drehzahl im warmen Zustand, Kaltseitentemperatur und Spiel kontrollieren. Kein Ausgleich durch unzulässige Dochtlänge. Die Rechenfälle in Auslegung.md ersetzen den Versuch nicht.'),
('08    Laufprotokoll','Datum / Prüfer ___________________________________\nAufwärmen ______ min     Dauer ab Loslassen ______ min\nDrehzahl Anfang / Ende __________ / __________ min⁻¹\nMax. Temperatur Tank / Block _________ / _________ °C\nAnschübe ______     Unterbrechungen ______     Last ____\nBefund und Unterschrift ___________________________')]])
c.showPage();c.save()

