# stirlingmotor · G 30 Gamma-Stirlingmotor

[Startseite](output/Start.html) · [Komplettpaket](G30-Bauvorlage.zip) · [Offline-WebViewer](output/WebViewer.html)

Die [Funktionsdemo](output/WebViewer.html#demo) zeigt den Kurbeltrieb in Zeitlupe. Im Schnitt lassen sich Verdränger, Arbeitskolben und die Lufträume bei jedem Kurbelwinkel betrachten. Die Demo läuft vollständig offline.

Zum Betrachten und Fertigen genügt der entpackte Inhalt der ZIP-Datei. Version A ist ein digital geprüfter Prototyp. Die Betriebsgrenzen des Brenners und der 15-Minuten-Lauf sind offen. [Prüfbericht](output/Pruefbericht.md) und [Brennerhinweise](output/Brenner.md) lesen.

## Erzeugung unter Windows

Ab Projektwurzel mit Python 3.12, cadquery-ocp-novtk 8.0.1.1.0, numpy 2.3.5, reportlab 4.4.10, PyMuPDF und Pillow. Schriften Arial und Arial Bold aus dem Windows-Schriftordner. Node.js 24 für den Viewer. Für dessen Tests zusätzlich Playwright sowie lokales Chrome und Edge.

```powershell
New-Item -ItemType Directory -Force tmp,output/STEP,output/pdf
python src/cad.py
python src/check.py
python src/thermo.py
python src/makeparts.py
python src/mount.py
node viewer/build.cjs
node viewer/test.cjs
node viewer/test.cjs --edge
python src/review.py
python src/package.py
```

Die Erzeugung überschreibt die entsprechenden Ausgaben. Das Modell liegt in src/cad.py. Maßtabellen in src/specs.py, Montageanweisungen, Rechenansätze, Prüfgrenzen, Texte in output/Brenner.md und output/Pruefbericht.md sowie Layout sind auf Revision A abgestimmt. Bei Änderungen diese Angaben und die Geometrie gemeinsam fortschreiben. Die PNG-Prüfbilder der Zeichnungen liegen nach dem Lauf in tmp. Die ZIP-Datei enthält nur die nutzbaren Unterlagen aus output.
