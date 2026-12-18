# G 30 · Digitaler Prüfbericht

**Stand A · Prototyp.** Der feste Maschinenbauraum wird eingehalten. Die Funktionsprüfung am gebauten Motor und die Freigabe für Betrieb mit offener Flamme stehen aus. Die Einsatzgrenzen des konkreten Brenners vor dem Zünden klären.

## Geometrie und Datensatz

- Gemeinsamer parametrischer Volumensatz in mm. 22 Fertigungspositionen, 5 Kaufpositionen, 42 Einbauteile. STEP-Einzelteile stehen in Einbaulage, auch die geneigte Position 11. Die Fertigungsansichten sind auf die jeweilige Bearbeitungsachse ausgerichtet. Die Nummer hinter G30- bezeichnet die Position. 00 steht für die Baugruppe.
- Alle 23 STEP-Dateien mit OpenCascade erneut eingelesen. Für jedes der 42 eingebauten und 22 einzeln exportierten Volumen Gültigkeit, sechs Grenzkoordinaten und Volumen mit dem ursprünglichen Körper verglichen. Abweichungen unter 0,0001 mm bzw. 0,0001 mm³. Einzelwerte in [STEP-Pruefung.csv](STEP-Pruefung.csv). Rücklesen im gleichen CAD-Kern prüft keine Fremdsoftware.
- Fertigung mit 23 A3-Blättern einschließlich 02b für die Kanäle. Die Maßtabellen sind Teil der Zeichnung. 7 A3-Blätter Montage mit Stückliste. Ansichten aus dem Volumenmodell projiziert, Fertigungsangaben manuell festgelegt. Alle Blätter gerendert, Seitenränder und Zuordnung geprüft. Eine unabhängige Werkstattprüfung und die Abnahme der Istmaße bleiben offen.
- Lokaler Viewer aus den CAD-Flächen mit 33 408 Dreiecken. 42 Einbaulagen und die Dreieckskoordinaten beim Einbetten geprüft. Die Rundung der Koordinaten bei der Übertragung liegt unter 0,00002 mm. Am Netz sind gekrümmte Flächen facettiert. Offline-Test in Chrome und Edge einschließlich Drehen, Verschieben, Zoom, Teileauswahl, Isolation und Rücksetzen. Die Kamera ist beweglich, die Kurbelstellung fest.
- Gewinde als Nennzylinder, Schrauben ohne Antrieb, Lager und Brenner als Einbauhüllen. Brenner inklusive vorsorglich 5 mm Dochtzugabe, Docht-Ø 4 als Platzhalter. Nahtüberhöhungen, Klebstofffilme, Kantenbrüche, Schutzvorrichtung des Prüfplatzes und Messmittel sind nicht modelliert. Keine Fertigung direkt aus dem Dreiecksnetz.

## Bewegung und feste Hülle

X von 0 bis 290, Y von −75 bis +75, Z von 0 bis 136. Grundplatte und oberer Radumfang bestimmen die Grenzen bei jeder Stellung. In einem 300-mm-Würfel die Platte mittig platzieren, nominal je 5 mm Reserve längs und 75 mm quer. Oben bleiben 164 mm. Selbst bei pauschal 100 K Erwärmung und 24 µm/(m·K) wächst eine freie 290-mm-Platte nur um 0,70 mm. Einbaumaß und thermische Verformung vor Ort prüfen. Diese Rechnung definiert keine sichere Betriebstemperatur.

[Huellmasse.csv](Huellmasse.csv) gibt für alle 42 Instanzen die nominalen Grenzen über die ganze Umdrehung an. Für translatorische Teile sind beide Totpunkte maßgebend. Bei den kapselartigen Pleueln ist der Rand jeweils 3,5 vom Verbindungssegment entfernt. Bei Rotation gilt der größte Radius um die Hauptachse, für die Schraubenecke 35 beispielsweise √(15² + 1,5²). [Bewegung.csv](Bewegung.csv) enthält die Kinematik von 0 bis 360° in 0,1°-Schritten. Dezimalpunkt und Semikolon als Feldtrenner.

| Merkmal | Bereich bzw. nominale Reserve |
|---|---|
| Verdränger 04/05 | linke Fläche X27…45, rechte Fläche X79…97. Links 2, rechts 3 frei |
| Stange und Gabel 06/08 | Stange X75…157 als Gesamthülle, Gabelbeginn frühestens X133. Abstand zu 07 mindestens 3 |
| Kolben 10 | Stirn X116…128, Abstand zum Absatz mindestens 2. Heck höchstens X148, bleibt 5 in der Buchse |
| Pleuel 11 / 12 | Schwenkwinkel ±8,35° / ±4,31°. Schlitzgrund je 5 vor Auge, Reserve 1,5 |
| Arbeitspleuel im Rohr | Ab Bolzen maximal 23 bis zur Mündung. Radialbedarf ≤ √((23 tan 4,31° + 3,5 / cos 4,31°)² + 2²) = 5,61 bei Radius 8 |
| Schwungrad | Unterkante Z24, 14 über der Platte. Seitlich 5 bis zum Bock |
| Seitenspiel | Gabel und Zapfen jeweils 4,4 frei für 4 dickes Pleuel. Welle axial gesamt 0,20 |

72 Stellungen in 5°-Schritten als starre Körper im CAD-Kern geprüft. Statische Paare einmal, bewegte Paare nach Vorauswahl über die räumlichen Hüllen. 2 413 boolesche Schnittprüfungen, keine positive Durchdringung über 0,00001 mm³. Die anfänglich fehlenden vier Bohrungen der Lagerböcke in 01 wurden vor der Wiederholungsprüfung ergänzt. Die kontinuierlichen Hüllmaße begrenzen die Bewegung auch zwischen Prüfwinkeln. Die Schnittprüfung ist diskret. Sie simuliert weder Reibkontakt noch Schwingungen.

## Toleranzen und Wärme

Die folgenden Lastfälle sind Prüfannahmen, keine gemessenen Temperaturen. Längenänderung α · L · ΔT. Angesetzte α in µm/(m·K) für Aluminium 24, Edelstahl 18, Messing 20, Bronze 18 und Graphit 6. Vor dem Fügen Werkstoffdaten und Istspiele abgleichen.

- Verdränger radial kalt mindestens (30 − 28,70)/2 = 0,65 bezogen auf die Stangenachse. Bei 300 K zusätzlicher Erwärmung des Verdrängers ohne Erweiterung der Hülse gehen rund 0,078 verloren. Für die Ausrichtung 0,10 und für Schiefstand, Lagerluft und Durchbiegung zusammen 0,20 reservieren. Rest rund 0,27. Am montierten Teil kontrollieren. Verzug beim Schweißen kann die Annahme überschreiten.
- Axial bei Montage die Lage X216 zur Flanschfläche X100 auf 116 ±0,10 einstellen. Für den linken Spalt 2 eine Kette aus 0,10 Achsabstand, 0,02 Hubradius, 0,02 Pleuel, 0,10 Verdrängerbaugruppe, 0,05 Bohrtiefe und 0,10 für Gelenke und Fugen ansetzen. Selbst weitere 0,64 für 118 Edelstahl bei 300 K und 0,30 für Rahmen und Pleuel lassen rechnerisch 0,67. Rechts ist der Nennspalt größer. Bei 10 bleiben aus 2 nach 0,10 Achsabstand, 0,13 Block und Sitztiefe, je 0,02 für Pleuel, Radius und Kolbenmaß, 0,10 Gelenken und 0,40 Wärmereserve rund 1,21.
- 06/07 kalt mindestens 10 µm Durchmesserspiel. Eine 80 K heißere Stange verbraucht bei gleicher Ausdehnungszahl rund 5,8 µm. Der verbleibende Abstand ist klein. Gemessene Erwärmung, Geradheit, Spiel im Betrieb und Leichtlauf nachfühlen, sobald der Aufbau gefahrlos kalt ist. Bereits geringe Verkantung oder Verschmutzung kann blockieren.
- 09/10 bei je 40 K Erwärmung rechnerisch 9 µm zusätzliches Durchmesserspiel. Wäre nur der Graphit 80 K wärmer, gingen 7,7 µm verloren. Im eingebauten Zustand auf Formfehler und Leckage prüfen. Laufbahnen müssen trocken und sauber bleiben.
- Pleuel und Kurbel bei zentrierter Welle ausrichten, seitlicher Versatz der Mittelebenen höchstens 0,03. Mindestluft am Kopf bei 4,37 minus 4,00 halbiert, abzüglich 0,125 Wellenverschiebung und 0,03 Versatz rund 0,03. Die Gabel bietet zusätzliches Spiel. Keine Seitenkraft zulassen. Temperaturunterschiede können diese kleine Reserve aufzehren.

## Zugang und Freigabe

Schrauben 33 werden von unten eingesetzt. Am Flansch beträgt der Abstand der Schraubenachse zur Rohraußenwand 19,09 − 15,5 = 3,59. Für die Köpfe mit Radius 2,75 bleiben rund 0,84. Einen langen geraden Innensechskantschlüssel axial zuführen. Die Kurbeln zur Einstellung nur kalt drehen, bis der radiale Zugang frei ist. 21 zuletzt von außen einsetzen. Zwischen 31 und 03 bleiben nominal 18,5 über der angenommenen Dochtspitze. Kalte Entnahme um 4 nach oben und nach vorn. Die Werkzeug- und Löschwege wurden geometrisch abgeschätzt, ohne reales Werkzeug, Brenner oder Löschgerät.

Für zylindrische Metallsitze ist [Henkel LOCTITE 648](https://next.henkel-adhesives.com/us/en/products/industrial-adhesives/central-pdp.html/loctite-648/BP000000450730.html) vorgesehen, für die starre Flanschfläche [Henkel LOCTITE 518](https://next.henkel-adhesives.com/us/en/products/industrial-sealants/central-pdp.html/loctite-518/BP000000153476/variation/2096062.html). Die Produktangaben ersetzen keine Erprobung der Verbindung. Als Versuchsprodukt für 14 ist [Henkel LOCTITE EA 9492](https://next.henkel-adhesives.com/uk/en/products/industrial-adhesives/central-pdp.html/loctite-ea-9492/SAP_IB-56735.html) gewählt. Die Haftung auf dem tatsächlich beschafften Graphit muss gesondert qualifiziert werden.

**Offen vor Betrieb** sind die Abnahme der Fügeverbindungen, Warmlaufspiele und Temperaturen, der zulässige Brennereinbau einschließlich Löschweg und Füllgrenze sowie der beaufsichtigte Laufversuch. Ohne diese Prüfungen keine Betriebsfreigabe. Die 15 Minuten beginnen erst beim Loslassen nach einmaligem Anschub.

