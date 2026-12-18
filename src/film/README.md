# G 30 · Lehrvideo

Die Ausgangsgeometrie liegt in `tmp/model.json` aus `src/cad.py`. Das Video kombiniert animierte CAD-Bauteile mit vereinfachten Funktionsbildern. Die Drehgeschwindigkeit dient der Veranschaulichung. Fallzeiten und Strömung sind schematisch dargestellt. Maßgeblich für die Montage bleibt `output/pdf/G30-Montage.pdf`, Stand A.

## Erzeugung unter Windows

Ab Projektwurzel mit Python 3.12 x64, NumPy, Pillow, Skia-Python 144.1, Piper-TTS 1.9.2, ONNX Runtime und imageio-ffmpeg. Als Schriftarten dienen Segoe UI und Cascadia Mono. Zum Übersetzen des Renderers wird der x64-Compiler von MSVC benötigt. Alle Zwischendateien liegen in `tmp/film`.

In einer PowerShell mit verfügbarem `cl.exe` ausführen. Falls die Pakete lokal in `tmp/film/lib` installiert wurden, vorab `$env:PYTHONPATH="$pwd\tmp\film\lib"` setzen.

```powershell
New-Item -ItemType Directory -Force tmp/film
python -m piper.download_voices --download-dir tmp/film de_DE-thorsten-high
Push-Location tmp/film
cl.exe /nologo /O2 /GS- /fp:fast /LD ..\..\src\film\studio.cpp /Fe:studio.dll /link /NOENTRY /NODEFAULTLIB
Pop-Location
python src/film/voice.py
python src/film/render.py
python src/film/mix.py
```

Der Text in `voice.py` bestimmt die Szenendauer. Für die lokal synthetisierte Sprache wird das deutsche Piper-Modell `de_DE-thorsten-high` verwendet. Die Musik entsteht in `mix.py`. Die fertigen Dateien liegen in `output/G30-Lehrvideo.mp4` und `output/G30-Lehrvideo.srt`. Das MP4 enthält außerdem eine zuschaltbare Untertitelspur und 14 Kapitel.
