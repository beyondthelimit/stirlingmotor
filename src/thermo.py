"""Rechenanhang G 30. Dateierzeugung mit Python 3 und NumPy ab 2.0."""
from pathlib import Path
from math import pi, log
import numpy as np

root = Path(__file__).resolve().parents[1]
Pa, R, cp = 101325., 287., 1005.
mu, rho = 2.0e-5, 1.05
N = 3600
tau = 2*pi
a = np.arange(N) * (tau/N)
def A(d): return pi*d*d/4
Lchannel = 87+6+8 - 16/3*2**3/A(4)
Vcavity = (A(28.6)*52 - 1034.973 - 1086.453 - A(4)*4)*1.e-9
def rod(r, L, ang):
    b = np.arcsin(r*np.sin(ang)/L)
    return 216+r*np.cos(ang)-L*np.cos(b), b

def diff(x, dt): return (np.roll(x,-1)-np.roll(x,1))/(2*dt)
def periodic(x, dt):
    # Integral über periodische Messreihe. Mittelwert entfernen.
    y = x - x.mean()
    z = np.cumsum((np.roll(y,1)+y)*(.5*dt))
    return z-z.mean()

def geometry(phase):
    w, bw = rod(6,80,a)
    d, bd = rod(9,62,a+np.deg2rad(phase))
    work = A(16)*(w-128)*1.e-9
    head = A(30)*(d-143)*1.e-9
    cold = (A(30)-A(4))*(166-d)*1.e-9
    gap = (A(30)-A(28.6))*52*1.e-9
    dead = (A(4)*Lchannel+(A(5)-A(4))*12)*1.e-9
    return w*.001,d*.001,bw,bd,work,head,cold,gap,dead

wheel = (A(112)-A(6.04)-6*A(32))*14*2700e-9
J = (A(112)*56**2/2-A(6.04)*3.02**2/2-6*A(32)*(16**2/2+34**2))*14*2700e-15
md,ms,mw = .01676, .01041, .00654
rd,rw = .01558, .01986

def gas(C, T, dt, diameter, play):
    # m·R = p·C, C = sum(V/T). Äußere Spalte und belüfteter Hohlkörper.
    Ta, Ti = T
    Ci = Vcavity/Ti
    ext = pi*(.016/.009+.004/.018)*(.5*play*1e-6)**3/(12*mu)
    dv = diameter*.001
    if dv:
        B = 128*mu*.0016/(pi*dv**4)
        K = .5*rho/(.65*A(dv))**2
    def q(dp):
        if not dv: return dp*0
        return 2*dp/(B+np.sqrt(B*B+4*K*abs(dp)))
    def normalized(F): return (F+(Pa-(F/C).mean())/np.mean(1/C))/C
    ideal = normalized(np.zeros(N))
    p, pi_wave = ideal, np.zeros(N)
    for iteration in range(40):
        delta = p-pi_wave
        L, H = delta.min(), delta.max()
        if dv:
            for _ in range(38):
                middle = (L+H)/2
                if q(delta-middle).mean()>0: L=middle
                else: H=middle
        vent = q(delta-(L+H)/2)
        leak = ext*(p-Pa)
        new = normalized(-Pa/Ta*periodic(vent+leak,dt))
        pi_new = Pa/Ta*periodic(vent,dt)/Ci
        error = max(abs(new-p).max(), abs(pi_wave-pi_new).max())
        p,pi_wave = new,pi_new
        if error < 1.e-5: break
    assert error < 1.e-5 and abs(p.mean()-Pa)<1e-5
    return ideal,p,leak,vent

def run(Th=450,Tc=325,n=300,phase=90,play=13,vent=.15,factor=1):
    tm = (Th-Tc)/log(Th/Tc) if Th!=Tc else Tc
    w,d,bw,bd,Vw,Vh,Vc,Vg,Vt = geometry(phase)
    V = Vw+Vh+Vc+Vg+Vt
    dt = 60/(n*N)
    om = tau*n/60
    def D(x): return diff(x,dt)
    C = Vh/Th+(Vc+Vw+Vt)/Tc+Vg/tm
    ideal,p,leak,qv = gas(C,(Tc,tm),dt,vent,play)
    def W(power): return power.sum()*dt*1000
    net = (p-Pa)*D(V)
    # Druckverluste, linearer Widerstand und lokale Verluste
    h,L,c = .0007,.052,pi*.0293
    ag = c*h
    qg = D(p/Pa*Vh)+ag*D(d)/2
    qt = D(p/Pa*Vw)+leak*(8/9)
    def local(q, area, zeta): return .5*rho*zeta*abs(q)**3/area**2
    Pg = (12*mu*L/(c*h**3)*qg**2+mu*L*c/h*D(d)**2
          +local(qg,ag,2))
    Pt = 128*mu*.001*Lchannel/(pi*.004**4)*qt**2+local(qt,A(.004),4)
    # Pleuelzug, Gleitreibung und Lager. Vertikale Stützreaktionen
    # der Führungsbuchse mit Druckpunkten 2 mm von den Enden.
    gravity = 9.81
    Fw = (p-Pa)*A(.016)-(mw+rw/2)*D(D(w))
    Fd = (p-Pa)*A(.004)-(md+ms+rd/2)*D(D(d))
    Nw = (mw+rw/2)*gravity+abs(Fw*np.tan(bw))
    # Momente um den linken angenommenen Druckpunkt bei x=114 mm
    def reactions(Fy):
        R2 = ((d-.08092-.114)*md*gravity+(d-.02475-.114)*ms*gravity+
              (d-.114)*(rd/2*gravity+Fy))/.014
        R1 = (md+ms+rd/2)*gravity+Fy-R2
        return abs(R1)+abs(R2)
    Nd = np.maximum(reactions(Fd*np.tan(bd)),reactions(-Fd*np.tan(bd)))
    Pd = .15*Nd*abs(D(d))
    Pw = .12*Nw*abs(D(w))
    def pins(F,b,m,drag):
        load = (abs(F)+drag)/np.cos(b)+m*gravity
        return .12*.0015*load*(abs(D(b))+abs(om-D(b)))
    Pp = pins(Fd,bd,rd,.15*Nd)+pins(Fw,bw,rw,.12*Nw)
    Pm = Pd+Pw+Pp+.0004*om
    balance = net-Pg-Pt-factor*Pm
    # Energieänderung am Schwungrad bei konstanter mittlerer Gegenlast
    Ek = .5*(md+ms+rd/2)*D(d)**2+.5*(mw+rw/2)*D(w)**2
    Ep = gravity*(.009*rd*np.sin(a+np.deg2rad(phase))+.006*rw*np.sin(a))/2
    span = np.ptp(periodic(balance,dt)-Ek-Ep)*1000
    E = .5*J*om**2*1000
    return dict(Th=Th,Tc=Tc,n=n,phase=phase,play=play,vent=vent,factor=factor,
        ideal=W((ideal-Pa)*D(V)),gas=W(net),flow=W(Pg+Pt),fric=factor*W(Pm),
        g=W(Pg),t=W(Pt),bearing=W(Pm-Pd-Pw-Pp),pins=W(Pp),d=W(Pd),w=W(Pw),
        left=W(balance),power=W(balance)*n/60,E=E,span=span,
        lo=p.min()/1e3,hi=p.max()/1e3,leak=np.mean(abs(leak))*1e6,
        qv=np.mean(abs(qv))*1e6,heat=np.ptp(p*Vh/(R*Th))*cp*(Th-Tc)*n/60)

def de(x, digits=2):
    return f"{x:.{digits}f}".replace(".",",").replace("-","−")

def report():
    global a,N
    w,d,bw,bd,Vw,Vh,Vc,Vg,Vt = geometry(90)
    V=Vw+Vh+Vc+Vg+Vt
    r=run()
    assert abs(run(Th=325)['ideal'])<1.e-8
    assert abs(run(phase=-90)['ideal']+r['ideal'])<1.e-8
    assert abs(run(vent=0,play=0)['gas']-r['ideal'])<1.e-8
    assert np.isclose(np.ptp(Vw)*1e9,A(16)*12)
    assert np.isclose(np.ptp(Vh)*1e9,A(30)*18)
    original=a,N
    try:
        N=2*N
        a=np.arange(N)*tau/N
        assert abs(run()['left']-r['left'])<.001
    finally:
        a,N=original
    variants = [
        ("Bezugsfall",r),
        ("Kleine Spreizung",run(Th=370,Tc=345)),
        ("Warm",run(Th=420,Tc=355)),
        ("Warm, doppelte Reibung",run(Th=420,Tc=355,factor=2)),
        ("Doppelte Reibung",run(factor=2)),
        ("Beide Spiele 16 µm",run(play=16)),
        ("Halbe Drehzahl",run(n=150)),
        ("Doppelte Drehzahl",run(n=600)),
        ("Falsche Phase −90°",run(phase=-90)),
    ]
    rows = []
    for label, item in variants:
        cols = [label, f"{item['Th']}/{item['Tc']}", str(item['n'])]
        cols += [de(item[k]) for k in ("gas","flow","fric","left")]
        rows.append("| "+" | ".join(cols)+" |")
    tables = "\n".join(rows)
    f = lambda k, digits=2: de(r[k],digits)
    return f"""# G 30 · Auslegung und Grenzen

**Der Leerlauf erscheint bei ausreichendem Temperaturunterschied plausibel.** Bei 300 U/min und angenommenen effektiven Gastemperaturen von 450 und 325 K bleiben rechnerisch {f('left')} mJ je Umdrehung übrig. Bei 370 und 345 K fehlen {de(-variants[1][1]['left'])} mJ. Die Temperaturen im Gas, die Reibung und die Wärmeübertragung sind ungemessen. Der Rechenfall ist keine Betriebsfreigabe. Die 15 Minuten müssen am aufgebauten Motor nachgewiesen werden.

## 1 · Kurbelstellung und Gasräume

Blick von −Y auf Position 19, X nach rechts und Z nach oben. Der Arbeitszapfen 20/21 startet rechts, der Verdrängerzapfen 19/21 oben. **Gegen den Uhrzeigersinn** nimmt der Arbeitswinkel a zu. Der Verdränger eilt 90° voraus. Bei a = 90° schiebt er Gas zur kalten Seite, während der Arbeitskolben verdichtet. Bei 270° verdrängt er Gas zur heißen Seite, während der Arbeitskolben expandiert.

Alle folgenden Längen in mm. Für die X-Koordinate des Bolzens gilt s(r,L,b) = 216 + r cos b − √(L² − r² sin² b). Der Arbeitsbolzen folgt w = s(6,80,a), der Verdrängerbolzen d = s(9,62,a+90°). Mit A(D) = πD²/4 ergeben sich die folgenden Volumina.

| Raum | Berechnung in mm³ | Bereich in cm³ |
|---|---|---:|
| Heißer Endraum | A(30) · (d − 143) | {de(Vh.min()*1e6,3)} bis {de(Vh.max()*1e6,3)} |
| Kalter Endraum | [A(30) − A(4)] · (166 − d) | {de(Vc.min()*1e6,3)} bis {de(Vc.max()*1e6,3)} |
| Arbeitsraum | A(16) · (w − 128) | {de(Vw.min()*1e6,3)} bis {de(Vw.max()*1e6,3)} |
| Ringspalt am Verdränger | [A(30) − A(28,6)] · 52 | {de(Vg*1e6,3)} |
| Kanal und Stangenfreiraum | A(4) · {de(Lchannel,3)} + [A(5) − A(4)] · 12 | {de(Vt*1e6,3)} |

Die drei Ø4-Bohrungen im Kühlblock 02 sind bis zum Stopfen 22 mit 87 + 6 + 8 angesetzt. Die zwei halben Verschneidungen der Zylinder reduzieren die Summe um 42,67 mm³. Klebespalte gelten als verfüllt.

- Der Hub des Arbeitskolbens 10 beträgt 12 mm, das Hubvolumen {de(A(16)*12/1000,3)} cm³. Der Verdränger 04/05 verschiebt bei 18 mm Hub nach seinem Außendurchmesser {de(A(28.6)*18/1000,3)} cm³. Der heiße Endraum ändert sich um {de(np.ptp(Vh)*1e6,3)} cm³.
- Unverschobene Restvolumina aus beiden Endspalten, Arbeitsrest, Ringspalt und Kanal ergeben zusammen {de((Vh.min()+Vc.min()+Vw.min()+Vg+Vt)*1e6,3)} cm³. Diese Einzelminima treten zu verschiedenen Zeiten auf.
- Die gleichzeitig aufsummierten Räume reichen von {de(V.min()*1e6,3)} bis {de(V.max()*1e6,3)} cm³. Das geometrische Verdichtungsverhältnis Vmax/Vmin beträgt **{de(V.max()/V.min(),4)}**. Auch die eintauchende Stange 06 verändert das Volumen.
- Im Verdränger liegen weitere rund {de(Vcavity*1e6,2)} cm³. Nur die Drosselbohrung Ø0,15 in 05 verbindet diesen Hohlraum mit der kalten Seite. Bei langsamem Druckausgleich zählt er mit, bei Betriebsdrehzahl ist er weitgehend entkoppelt. Im Grenzfall eines völlig offenen Hohlraums fiele das geometrische Verhältnis auf {de((V.max()+Vcavity)/(V.min()+Vcavity),4)}.

## 2 · Arbeitsbilanz

In der Tabelle stehen alle Arbeiten in mJ je Umdrehung. Die Temperaturen beziehen sich auf das Gas. Positive Restarbeit beschleunigt das Rad bei der eingesetzten Drehzahl. Ein stationärer Leerlauf erfordert ein Gleichgewicht aus abgegebener Arbeit und Verlusten. Die Drehzahlen sind frei gewählte Rechenpunkte.

| Fall | heiß/kalt in K | U/min | Gas mit Leckage | Strömung | Mechanik | Rest |
|---|---:|---:|---:|---:|---:|---:|
{tables}

Im Bezugsfall sind das {f('power',0)} mW Überschuss bei 5 U/s. Die Bilanz kippt bei insgesamt {de((r['gas']-r['flow'])/tau)} mN·m mittlerem mechanischem Gegenmoment. Beim warmen Fall mit 420/355 K sind es nur {de((variants[2][1]['gas']-variants[2][1]['flow'])/tau)} mN·m. Zusätzliche Verluste durch Fluchtfehler, klemmende Lager, porösen Graphit oder Luftwiderstand können die Reserve aufbrauchen.

### Druck und Leckage

Rechnung über {N} gleichmäßige Winkelintervalle je Umdrehung mit idealer Luft und konstanten effektiven Raumtemperaturen. Der Spalt erhält das logarithmische Temperaturmittel (Th − Tc)/ln(Th/Tc), der Arbeitsraum und die Kanäle erhalten Tc. Der Druck ist räumlich einheitlich. Es gilt p = mR/Σ(Vᵢ/Tᵢ), R = 287 J/(kg·K). Der zeitliche Mitteldruck liegt nach Ausgleich bei 101,325 kPa. Das Integral ∮(p − p₀) dV ergibt bei geschlossener Gasmasse {f('ideal')} mJ. Die entlüftete Variante erreicht {f('gas')} mJ bei {f('lo',1)} bis {f('hi',1)} kPa Absolutdruck.

Für den periodischen Massenausgleich wird mR über die Zeit integriert, mit dm/dt ≈ −p₀(Qextern + QDeckel)/(R·Tc). Der Hohlraum erhält den Gegenstrom durch den Deckel und hat im Modell die Temperatur des Ringspalts. Die mittleren Massenströme verschwinden über eine Periode. Die Näherung linearisiert die Dichte für die Leckströme.

- Konzentrische Spalte an Kolben 10 und Stange 06 mit je 13 µm Durchmesserspiel, Dichtlänge 9 und 18 mm. Pro Spalt Q ≈ πD h³ Δp/(12 μL), h = halbes Durchmesserspiel. Der mittlere Betrag des äußeren Volumenstroms beträgt {f('leak',3)} cm³/s. Exzentrizität, Verschleiß und Wärmespiel können ihn deutlich erhöhen.
- Für den Deckelkanal mit Länge 1,6 mm werden Rohrwiderstand und Blendenverlust addiert. Es gilt Δp ≈ 128 μL Q/(πD⁴) + ρ Q·abs(Q)/(2·(0,65 A)²). Der mittlere Betrag beträgt {f('qv',3)} cm³/s. Die Rechnung setzt eine freie Bohrung voraus.

### Verlustansätze

Alle Stoffwerte und Reibwerte sind Rechenannahmen. Einheiten in den Strömungsgleichungen sind SI. Für Luft gelten μ = 20 µPa·s und ρ = 1,05 kg/m³. Volumenstrom näherungsweise aus der zeitlichen Ableitung von pV/p₀ im heißen Endraum bzw. Arbeitsraum, im Ringspalt korrigiert um die bewegte Wand.

| Verlust | Ansatz | mJ/U |
|---|---|---:|
| Verdrängerspalt | ebener Spalt, 0,7 mm hoch, Breite π · 29,3 mm, Länge 52 mm, Wandreibung und örtlicher Verlustbeiwert 2 | {f('g')} |
| Überströmkanal | Ø4, viskoser Rohrwiderstand wie oben, örtlicher Verlustbeiwert 4 | {f('t')} |
| Stange in 07 | Gleitwert 0,15, zwei Stützkräfte bei X = 114 und 128 | {f('d')} |
| Graphit in 09 | Gleitwert 0,12, Gewicht und Pleuerschrägstellung | {f('w')} |
| Bolzen 13, 14 und Zapfen 21 | Gleitwert 0,12, Reibradius 1,5 mm, relative Gelenkgeschwindigkeiten | {f('pins')} |
| Lager und sonstiger Grundwiderstand | zusammen pauschal 0,40 mN·m | {f('bearing')} |

Für den Spalt beträgt die viskose Verlustleistung 12 μ L Q²/(B h³) + μ L B u²/h mit Breite B, Höhe h und Wandgeschwindigkeit u. Lokale Verluste werden als ζ ρ · abs(Q)³/(2A²) berücksichtigt. Pulsierende Strömung und Kompressibilität bilden diese Ansätze nur näherungsweise ab.

Die Normalkräfte berücksichtigen das Gewicht und die Querkomponenten der Pleuelkräfte aus Gasdruck und Beschleunigung. Die Hälfte jeder Pleuelmasse zählt zum Schieber. Für die Stange wird aus beiden möglichen Vorzeichen der Querlast jeweils die größere Summe der Stützkräfte verwendet. Gerundete Massen aus den Volumina der Bauteile mit Dichten in g/cm³ von 2,7 für Alu, 7,9 für Stahl, 8,5 für Messing und 1,8 für Graphit ergeben 16,76 g für 04/05, 10,41 g für 06/08/13, 6,54 g für 10/14 sowie 15,58 und 19,86 g für 11 und 12.

## 3 · Schwungrad und Wärmehaushalt

Schwungrad 16, Ø112 × 14, Bohrung Ø6,04, sechs Löcher Ø32 auf Radius 34. Mit der Massenträgheit der Vollscheibe abzüglich Nabenbohrung und sechs versetzter Teilscheiben nach dem Satz von Steiner ergeben sich {de(wheel*1000)} g und J = {de(J*1e4,3)} · 10⁻⁴ kg·m². Bei 300 U/min speichert das Rad ½Jω² = {f('E',1)} mJ. Die berechnete Energieschwankung von Spitze zu Spitze beträgt rund {f('span',1)} mJ. Dafür wurde die mittlere Überschussleistung abgezogen und die Änderung der Bewegungsenergie der Schieber sowie der Lageenergie der Pleuel einbezogen. Das entspricht näherungsweise {de(50*r['span']/r['E'],1)} % Drehzahlschwankung bei dieser Drehzahl. Die Schätzung vernachlässigt Unwucht, Haftreibung und die übrigen rotierenden Trägheiten.

Für die Erwärmung der je Zyklus ausgetauschten heißen Gasmasse ohne Wärmerückgewinnung ergibt sich die Größenordnung Δm · cp · (Th − Tc) · n/60 = **{f('heat',1)} W**. Hierbei ist Δm die Spannweite von pVheiß/(R·Th) und cp = 1005 J/(kg·K). Hinzu kommen Expansionswärme und Verluste. Durch die Ø31/30-Wand von 03 könnten bei angesetzten 16 W/(m·K), 50 mm Leitweg und 200 K Wanddifferenz weitere {de(16*(A(31)-A(30))*1e-6*200/.05,1)} W zum Block gelangen.

Zum Vergleich ergeben 0,035 m² angenommene freie Kühlfläche von 02, 30 K Differenz zur Umgebung und 5 bis 10 W/(m²·K) freie Konvektion etwa 5 bis 11 W. Allein der Block mit rund 0,79 kg und angenommener Wärmekapazität 900 J/(kg·K) würde sich bei 5 W ungekühltem Überschuss in 15 min um rund 6 K erwärmen. Grundplatte, Strahlung, Flammenführung, Wärmerückgewinnung im Ringspalt und wechselnde Wandtemperaturen sind offen. Die Bilanz reicht nicht, um die eingesetzten Gastemperaturen oder die Aufwärmzeit vorherzusagen.

## 4 · Gegenprobe am Aufbau

1. Kalt und ohne Brenner die freie Bewegung, die Phasenstellung und die Dichtheit gemäß Montageunterlagen prüfen. Für einen Auslaufversuch den Motor von Hand in Bewegung setzen und berührungslos die Drehzahl erfassen. Der mittlere Widerstand lässt sich grob aus J · abs(Δω/Δt) abschätzen. Ein geschlossener, kalter Motor enthält dabei zusätzlich Gasverluste.
2. Vor dem Heißtest die Bedingungen in [Brenner.md](Brenner.md) klären. Bei zulässigem Versuch Aufwärmzeit, Blocktemperatur seitlich nahe 07, Drehzahl und Laufzeit protokollieren. Die gemessene Wandtemperatur ist nur ein Vergleichswert für die angenommenen Gastemperaturen.
3. Nach dem Aufwärmen einmal anschieben und ab dem Loslassen messen. Das Ziel ist erst bei mindestens 15 Minuten unter Aufsicht mit Wärmezufuhr, ohne Last, Unterbrechung oder erneutes Anschieben erreicht.

Die Rechenkontrolle prüft beide Hübe, verschwindende ideale Kreisarbeit bei gleichen Temperaturen, das Vorzeichen beim Phasentausch und die Übereinstimmung mit dem geschlossenen Modell ohne Leckströme. Eine nachgerechnete Verdopplung der Winkelauflösung auf {2*N} Intervalle verändert die Restarbeit im Bezugsfall um weniger als 0,001 mJ. Diese numerische Genauigkeit sagt nichts über die Güte der physikalischen Annahmen aus.
"""

if __name__ == '__main__':
    result=report()
    (root/'output'/'Auslegung.md').write_text(result,encoding='utf-8')
    print(result.splitlines()[2])
