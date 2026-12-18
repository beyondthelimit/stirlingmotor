from pathlib import Path
from html import escape
import json,re,csv,zipfile
import pymupdf
out=Path('output')
parts=json.load(open('tmp/model.json'))
bom=list(csv.reader((out/'Stueckliste.csv').open(encoding='utf-8-sig'),delimiter=';'))
docs=pymupdf.open(out/'pdf/G30-Fertigung.pdf')
plan=pymupdf.open(out/'pdf/G30-Montage.pdf')
assert len(docs)==23 and len(plan)==7
index=['<table>']
for n,(i,q,name,m,a) in enumerate(bom):
 id=i
 if n:
  assert sum(p['id']==i and p['name']==name for p in parts)==int(q)
  assert name in plan[3].get_text()
  if int(i)<30:
   pg=docs[n-1+(n>2)].get_text()
   assert 'G30-'+i in pg and name in pg and m in pg
   id=f'<a href="STEP/G30-{i}.step">{i} ↗</a>'
 index.append('<tr>'+''.join(f'<td>{x}</td>' for x in [id,q,name,m,a])+'</tr>')
index.append('</table>')
def inline(t):
 t=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',escape(t))
 t=re.sub(r'\[(.*?)\]\((.*?)\)',r'<a href="\2">\1</a>',t)
 return t.replace('href="Brenner.md"','href="#brenner"')
def doc(fn,ident):
 lines=(out/(fn+'.md')).read_text(encoding='utf8').splitlines()
 result=[f'<article id="{ident}">']
 table=False
 for t in lines:
  if table and not t.startswith('|'):result.append('</table>');table=False
  if t.startswith('|'):
   if not table:result.append('<table>');table=True
   if '---' not in t:result.append('<tr>'+''.join('<td>'+inline(a.strip())+'</td>' for a in t[1:-1].split('|'))+'</tr>')
  elif t.startswith('#'):
   n=t.index(' ')+1
   result.append(f'<h{n}>'+inline(t[n:])+f'</h{n}>')
  elif t.strip():
   result.append('<p>'+inline(re.sub(r'^- ','• ',t))+'</p>')
 return '\n'.join(result)+'</article>'
page="""<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>G 30 · Bauunterlagen</title><style>
*{box-sizing:border-box}body{margin:0;color:#163441;font:16px/1.6 system-ui,sans-serif;background:#f3f6f7}
main{width:min(1020px,100%);margin:auto}article,header{padding:clamp(16px,4vw,48px);background:white;margin-bottom:20px;overflow:auto;scroll-margin-top:70px}
a{color:#006860;font-weight:600;text-underline-offset:3px}nav{background:#163441;position:sticky;top:0;padding:14px;display:flex;gap:24px;overflow:auto;white-space:nowrap}nav a{color:white;text-decoration:none}
h1,h2,h3,h4{line-height:1.16;color:#103746}h1{font-size:clamp(30px,5vw,50px);margin:12px 0 20px;letter-spacing:-.03em}h2{font-size:30px}h3{margin-top:32px}
small{font-weight:700;letter-spacing:2px;color:#007367}.warn{border-left:4px solid #b54722;background:#fbf0e9;padding:14px}
table{width:100%;border-collapse:collapse;font-size:14px}td{padding:7px 10px;vertical-align:top}tr:nth-child(odd){background:#eff4f6}tr:first-child{font-weight:bold;background:#d8e8ec}
.links{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0}.links a{background:#edf4f6;padding:10px 15px;text-decoration:none;border-radius:4px}.links a:first-child{background:#076c64;color:white}
@media print{body{font-size:10pt;background:white}nav,.links{display:none}article,header{padding:0;break-before:page;overflow:visible}table{font-size:8pt}h2,h3,h4{break-after:avoid}tr{break-inside:avoid}a{color:inherit}}
</style><main><nav><a href="#start">G 30</a><a href="#teile">Stückliste</a><a href="#pruefen">Prüfbericht</a><a href="#auslegung">Auslegung</a><a href="#brenner">Brenner &amp; Sicherheit</a></nav>
<header id="start"><small>STIRLINGMOTOR &nbsp; / &nbsp; PROTOTYP A</small>
<h1>Gamma-Stirlingmotor</h1>
<p>290 × 150 × 136 mm &nbsp; · &nbsp; 42 Teile &nbsp; · &nbsp; 27 Positionen &nbsp; · &nbsp; 90° Phasenversatz</p>
<div class="links"><a href="WebViewer.html">3D-Modell öffnen ↗</a><a href="WebViewer.html#demo">Funktionsdemo ▶</a><a href="pdf/G30-Montage.pdf">Montage · PDF</a><a href="pdf/G30-Fertigung.pdf">Fertigung · PDF</a><a href="STEP/G30-00.step">Baugruppe · STEP</a></div>
<p class="warn"><b>Der 15-Minuten-Lauf steht aus.</b> Vor einem Versuch mit Flamme die <a href="#brenner">Brennerbedingungen und Sicherheitsabstände</a> klären. Der Maschinenbauraum reicht als Sicherheitsabstand nicht aus.</p>
<p>Den Ordner vollständig entpacken. Im <a href="WebViewer.html">WebViewer</a> mit der linken Maustaste drehen, rechts verschieben, mit dem Mausrad zoomen und mit R zurücksetzen. Die <a href="WebViewer.txt">Kurzanleitung</a> erklärt Auswahl und Einzelausblendung.</p>
<p>Zuerst M 01 bis M 05 zur Einbaulage lesen. Die Teile nach Zeichnung und Maßtabelle fertigen. M 06 und M 07 gemeinsam für Montage und Abnahme verwenden. Die angegebenen Passungen gelten bei 20 °C.</p>
<p>Prüfdaten &nbsp; <a href="Huellmasse.csv">Hüllmaße</a> · <a href="Bewegung.csv">Kurbelumlauf</a> · <a href="STEP-Pruefung.csv">STEP-Rücklesen</a></p></header>
<article id="teile"><h2>Stückliste</h2><p>Die Positionen 01 bis 22 öffnen die einzelnen STEP-Dateien. Die Positionen 31 bis 35 sind Kaufteile. <a href="Stueckliste.csv">CSV öffnen</a></p>"""
page+=''.join(index)+'</article>'+doc('Pruefbericht','pruefen')+doc('Auslegung','auslegung')+doc('Brenner','brenner')+'</main></html>'
for href in re.findall('href="([^"]+)"',page):
 if not href.startswith(('https:','#')):assert (out/href.partition('#')[0]).is_file(),href
(out/'Start.html').write_text(page,encoding='utf8')
with zipfile.ZipFile('G30-Bauvorlage.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(out.rglob('*')):
  if f.is_file():z.write(f,Path('G30')/f.relative_to(out))
with zipfile.ZipFile('G30-Bauvorlage.zip') as z:
 assert z.testzip()==None
 print('ZIP',len(z.namelist()),'Dateien, STEP',sum(x.endswith('.step') for x in z.namelist()))
