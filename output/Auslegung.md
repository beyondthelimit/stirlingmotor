# G 30 · Auslegung und Grenzen

**Der Leerlauf erscheint bei ausreichendem Temperaturunterschied plausibel.** Bei 300 U/min und angenommenen effektiven Gastemperaturen von 450 und 325 K bleiben rechnerisch 21,80 mJ je Umdrehung übrig. Bei 370 und 345 K fehlen 3,74 mJ. Die Temperaturen im Gas, die Reibung und die Wärmeübertragung sind ungemessen. Der Rechenfall ist keine Betriebsfreigabe. Die 15 Minuten müssen am aufgebauten Motor nachgewiesen werden.

## 1 · Kurbelstellung und Gasräume

Blick von −Y auf Position 19, X nach rechts und Z nach oben. Der Arbeitszapfen 20/21 startet rechts, der Verdrängerzapfen 19/21 oben. **Gegen den Uhrzeigersinn** nimmt der Arbeitswinkel a zu. Der Verdränger eilt 90° voraus. Bei a = 90° schiebt er Gas zur kalten Seite, während der Arbeitskolben verdichtet. Bei 270° verdrängt er Gas zur heißen Seite, während der Arbeitskolben expandiert.

Alle folgenden Längen in mm. Für die X-Koordinate des Bolzens gilt s(r,L,b) = 216 + r cos b − √(L² − r² sin² b). Der Arbeitsbolzen folgt w = s(6,80,a), der Verdrängerbolzen d = s(9,62,a+90°). Mit A(D) = πD²/4 ergeben sich die folgenden Volumina.

| Raum | Berechnung in mm³ | Bereich in cm³ |
|---|---|---:|
| Heißer Endraum | A(30) · (d − 143) | 1,414 bis 14,137 |
| Kalter Endraum | [A(30) − A(4)] · (166 − d) | 2,083 bis 14,580 |
| Arbeitsraum | A(16) · (w − 128) | 0,402 bis 2,815 |
| Ringspalt am Verdränger | [A(30) − A(28,6)] · 52 | 3,351 |
| Kanal und Stangenfreiraum | A(4) · 97,605 + [A(5) − A(4)] · 12 | 1,311 |

Die drei Ø4-Bohrungen im Kühlblock 02 sind bis zum Stopfen 22 mit 87 + 6 + 8 angesetzt. Die zwei halben Verschneidungen der Zylinder reduzieren die Summe um 42,67 mm³. Klebespalte gelten als verfüllt.

- Der Hub des Arbeitskolbens 10 beträgt 12 mm, das Hubvolumen 2,413 cm³. Der Verdränger 04/05 verschiebt bei 18 mm Hub nach seinem Außendurchmesser 11,564 cm³. Der heiße Endraum ändert sich um 12,723 cm³.
- Unverschobene Restvolumina aus beiden Endspalten, Arbeitsrest, Ringspalt und Kanal ergeben zusammen 8,561 cm³. Diese Einzelminima treten zu verschiedenen Zeiten auf.
- Die gleichzeitig aufsummierten Räume reichen von 21,174 bis 23,598 cm³. Das geometrische Verdichtungsverhältnis Vmax/Vmin beträgt **1,1144**. Auch die eintauchende Stange 06 verändert das Volumen.
- Im Verdränger liegen weitere rund 31,23 cm³. Nur die Drosselbohrung Ø0,15 in 05 verbindet diesen Hohlraum mit der kalten Seite. Bei langsamem Druckausgleich zählt er mit, bei Betriebsdrehzahl ist er weitgehend entkoppelt. Im Grenzfall eines völlig offenen Hohlraums fiele das geometrische Verhältnis auf 1,0462.

## 2 · Arbeitsbilanz

In der Tabelle stehen alle Arbeiten in mJ je Umdrehung. Die Temperaturen beziehen sich auf das Gas. Positive Restarbeit beschleunigt das Rad bei der eingesetzten Drehzahl. Ein stationärer Leerlauf erfordert ein Gleichgewicht aus abgegebener Arbeit und Verlusten. Die Drehzahlen sind frei gewählte Rechenpunkte.

| Fall | heiß/kalt in K | U/min | Gas mit Leckage | Strömung | Mechanik | Rest |
|---|---:|---:|---:|---:|---:|---:|
| Bezugsfall | 450/325 | 300 | 34,02 | 2,45 | 9,77 | 21,80 |
| Kleine Spreizung | 370/345 | 300 | 7,04 | 2,10 | 8,68 | −3,74 |
| Warm | 420/355 | 300 | 17,56 | 2,23 | 9,03 | 6,31 |
| Warm, doppelte Reibung | 420/355 | 300 | 17,56 | 2,23 | 18,06 | −2,72 |
| Doppelte Reibung | 450/325 | 300 | 34,02 | 2,45 | 19,54 | 12,03 |
| Beide Spiele 16 µm | 450/325 | 300 | 33,99 | 2,45 | 9,77 | 21,77 |
| Halbe Drehzahl | 450/325 | 150 | 33,43 | 1,14 | 9,36 | 22,93 |
| Doppelte Drehzahl | 450/325 | 600 | 34,28 | 5,54 | 11,61 | 17,14 |
| Falsche Phase −90° | 450/325 | 300 | −34,99 | 2,46 | 9,78 | −47,24 |

Im Bezugsfall sind das 109 mW Überschuss bei 5 U/s. Die Bilanz kippt bei insgesamt 5,02 mN·m mittlerem mechanischem Gegenmoment. Beim warmen Fall mit 420/355 K sind es nur 2,44 mN·m. Zusätzliche Verluste durch Fluchtfehler, klemmende Lager, porösen Graphit oder Luftwiderstand können die Reserve aufbrauchen.

### Druck und Leckage

Rechnung über 3600 gleichmäßige Winkelintervalle je Umdrehung mit idealer Luft und konstanten effektiven Raumtemperaturen. Der Spalt erhält das logarithmische Temperaturmittel (Th − Tc)/ln(Th/Tc), der Arbeitsraum und die Kanäle erhalten Tc. Der Druck ist räumlich einheitlich. Es gilt p = mR/Σ(Vᵢ/Tᵢ), R = 287 J/(kg·K). Der zeitliche Mitteldruck liegt nach Ausgleich bei 101,325 kPa. Das Integral ∮(p − p₀) dV ergibt bei geschlossener Gasmasse 34,54 mJ. Die entlüftete Variante erreicht 34,02 mJ bei 91,2 bis 112,4 kPa Absolutdruck.

Für den periodischen Massenausgleich wird mR über die Zeit integriert, mit dm/dt ≈ −p₀(Qextern + QDeckel)/(R·Tc). Der Hohlraum erhält den Gegenstrom durch den Deckel und hat im Modell die Temperatur des Ringspalts. Die mittleren Massenströme verschwinden über eine Periode. Die Näherung linearisiert die Dichte für die Leckströme.

- Konzentrische Spalte an Kolben 10 und Stange 06 mit je 13 µm Durchmesserspiel, Dichtlänge 9 und 18 mm. Pro Spalt Q ≈ πD h³ Δp/(12 μL), h = halbes Durchmesserspiel. Der mittlere Betrag des äußeren Volumenstroms beträgt 0,048 cm³/s. Exzentrizität, Verschleiß und Wärmespiel können ihn deutlich erhöhen.
- Für den Deckelkanal mit Länge 1,6 mm werden Rohrwiderstand und Blendenverlust addiert. Es gilt Δp ≈ 128 μL Q/(πD⁴) + ρ Q·abs(Q)/(2·(0,65 A)²). Der mittlere Betrag beträgt 0,967 cm³/s. Die Rechnung setzt eine freie Bohrung voraus.

### Verlustansätze

Alle Stoffwerte und Reibwerte sind Rechenannahmen. Einheiten in den Strömungsgleichungen sind SI. Für Luft gelten μ = 20 µPa·s und ρ = 1,05 kg/m³. Volumenstrom näherungsweise aus der zeitlichen Ableitung von pV/p₀ im heißen Endraum bzw. Arbeitsraum, im Ringspalt korrigiert um die bewegte Wand.

| Verlust | Ansatz | mJ/U |
|---|---|---:|
| Verdrängerspalt | ebener Spalt, 0,7 mm hoch, Breite π · 29,3 mm, Länge 52 mm, Wandreibung und örtlicher Verlustbeiwert 2 | 2,36 |
| Überströmkanal | Ø4, viskoser Rohrwiderstand wie oben, örtlicher Verlustbeiwert 4 | 0,09 |
| Stange in 07 | Gleitwert 0,15, zwei Stützkräfte bei X = 114 und 128 | 4,05 |
| Graphit in 09 | Gleitwert 0,12, Gewicht und Pleuerschrägstellung | 0,71 |
| Bolzen 13, 14 und Zapfen 21 | Gleitwert 0,12, Reibradius 1,5 mm, relative Gelenkgeschwindigkeiten | 2,50 |
| Lager und sonstiger Grundwiderstand | zusammen pauschal 0,40 mN·m | 2,51 |

Für den Spalt beträgt die viskose Verlustleistung 12 μ L Q²/(B h³) + μ L B u²/h mit Breite B, Höhe h und Wandgeschwindigkeit u. Lokale Verluste werden als ζ ρ · abs(Q)³/(2A²) berücksichtigt. Pulsierende Strömung und Kompressibilität bilden diese Ansätze nur näherungsweise ab.

Die Normalkräfte berücksichtigen das Gewicht und die Querkomponenten der Pleuelkräfte aus Gasdruck und Beschleunigung. Die Hälfte jeder Pleuelmasse zählt zum Schieber. Für die Stange wird aus beiden möglichen Vorzeichen der Querlast jeweils die größere Summe der Stützkräfte verwendet. Gerundete Massen aus den Volumina der Bauteile mit Dichten in g/cm³ von 2,7 für Alu, 7,9 für Stahl, 8,5 für Messing und 1,8 für Graphit ergeben 16,76 g für 04/05, 10,41 g für 06/08/13, 6,54 g für 10/14 sowie 15,58 und 19,86 g für 11 und 12.

## 3 · Schwungrad und Wärmehaushalt

Schwungrad 16, Ø112 × 14, Bohrung Ø6,04, sechs Löcher Ø32 auf Radius 34. Mit der Massenträgheit der Vollscheibe abzüglich Nabenbohrung und sechs versetzter Teilscheiben nach dem Satz von Steiner ergeben sich 188,92 g und J = 3,497 · 10⁻⁴ kg·m². Bei 300 U/min speichert das Rad ½Jω² = 172,6 mJ. Die berechnete Energieschwankung von Spitze zu Spitze beträgt rund 8,9 mJ. Dafür wurde die mittlere Überschussleistung abgezogen und die Änderung der Bewegungsenergie der Schieber sowie der Lageenergie der Pleuel einbezogen. Das entspricht näherungsweise 2,6 % Drehzahlschwankung bei dieser Drehzahl. Die Schätzung vernachlässigt Unwucht, Haftreibung und die übrigen rotierenden Trägheiten.

Für die Erwärmung der je Zyklus ausgetauschten heißen Gasmasse ohne Wärmerückgewinnung ergibt sich die Größenordnung Δm · cp · (Th − Tc) · n/60 = **6,9 W**. Hierbei ist Δm die Spannweite von pVheiß/(R·Th) und cp = 1005 J/(kg·K). Hinzu kommen Expansionswärme und Verluste. Durch die Ø31/30-Wand von 03 könnten bei angesetzten 16 W/(m·K), 50 mm Leitweg und 200 K Wanddifferenz weitere 3,1 W zum Block gelangen.

Zum Vergleich ergeben 0,035 m² angenommene freie Kühlfläche von 02, 30 K Differenz zur Umgebung und 5 bis 10 W/(m²·K) freie Konvektion etwa 5 bis 11 W. Allein der Block mit rund 0,79 kg und angenommener Wärmekapazität 900 J/(kg·K) würde sich bei 5 W ungekühltem Überschuss in 15 min um rund 6 K erwärmen. Grundplatte, Strahlung, Flammenführung, Wärmerückgewinnung im Ringspalt und wechselnde Wandtemperaturen sind offen. Die Bilanz reicht nicht, um die eingesetzten Gastemperaturen oder die Aufwärmzeit vorherzusagen.

## 4 · Gegenprobe am Aufbau

1. Kalt und ohne Brenner die freie Bewegung, die Phasenstellung und die Dichtheit gemäß Montageunterlagen prüfen. Für einen Auslaufversuch den Motor von Hand in Bewegung setzen und berührungslos die Drehzahl erfassen. Der mittlere Widerstand lässt sich grob aus J · abs(Δω/Δt) abschätzen. Ein geschlossener, kalter Motor enthält dabei zusätzlich Gasverluste.
2. Vor dem Heißtest die Bedingungen in [Brenner.md](Brenner.md) klären. Bei zulässigem Versuch Aufwärmzeit, Blocktemperatur seitlich nahe 07, Drehzahl und Laufzeit protokollieren. Die gemessene Wandtemperatur ist nur ein Vergleichswert für die angenommenen Gastemperaturen.
3. Nach dem Aufwärmen einmal anschieben und ab dem Loslassen messen. Das Ziel ist erst bei mindestens 15 Minuten unter Aufsicht mit Wärmezufuhr, ohne Last, Unterbrechung oder erneutes Anschieben erreicht.

Die Rechenkontrolle prüft beide Hübe, verschwindende ideale Kreisarbeit bei gleichen Temperaturen, das Vorzeichen beim Phasentausch und die Übereinstimmung mit dem geschlossenen Modell ohne Leckströme. Eine nachgerechnete Verdopplung der Winkelauflösung auf 7200 Intervalle verändert die Restarbeit im Bezugsfall um weniger als 0,001 mJ. Diese numerische Genauigkeit sagt nichts über die Güte der physikalischen Annahmen aus.
