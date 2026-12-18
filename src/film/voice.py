from pathlib import Path
import numpy as np,json,wave
from piper_tts import PiperVoice,SynthesisConfig
folder=Path('tmp/film')
script=[
["Wie wird aus Wärme eine Drehbewegung?","In diesem Stirlingmotor übernimmt Luft diese Aufgabe."],
["Der Brenner erwärmt den Erhitzer von außen.","Am anderen Ende gibt der Kühlblock Wärme an die Umgebung ab."],
["Wandert der Verdränger nach rechts, strömt die Luft durch den schmalen Ringspalt zur heißen Seite."],
["Dort erwärmt sich die Luft und der Druck steigt.","Über einen Kanal wirkt dieser Druck auf den Arbeitskolben und schiebt ihn nach rechts."],
["Jetzt schiebt der Verdränger die Luft zurück zur kalten Seite.","Sie kühlt ab, der Druck sinkt und der Kolben kann sie leichter verdichten."],
["Über das Pleuel dreht der Arbeitskolben die Kurbel.","Das Schwungrad speichert Energie und trägt den Antrieb über die Totpunkte."],
["Zur Montage alle Teile reinigen und trocken zusammenstecken.","Dann Stopfen und Buchsen im Kühlblock einkleben. Der Luftkanal muss frei bleiben."],
["Nach dem Aushärten die Buchsen auf Endmaß bringen.","Den Graphitkolben trocken einpassen. Bei geschlossenem Kanal soll er deutlich langsamer absinken."],
["Die Stange des verschweißten Verdrängers von links einführen und den Gabelkopf befestigen.","Den Erhitzer zentrieren, am Flansch abdichten und über Kreuz festziehen."],
["Beide Pleuel mit ihren Bolzen montieren und sichern.","Nach dem Aushärten den Arbeitskolben mit der geschlossenen Seite voran einschieben."],
["Das Schwungrad mittig auf der Welle befestigen und auswuchten.","Lagerböcke und Distanzringe aufschieben. Die Lagersitze zeigen nach außen."],
["Von vorn gesehen zeigt der hintere Kurbelzapfen nach rechts, der vordere nach oben.","So eilt der Verdränger um neunzig Grad voraus."],
["Block und Lagerböcke mit trockenen Zapfen ausrichten und von unten festschrauben.","Erst dann die Zapfen sichern. Die Pleuel müssen frei schwenken."],
["Zum Schluss das Rad ohne Brenner langsam von Hand drehen.","Es darf nichts klemmen oder schleifen.","Für den Heißbetrieb fehlt noch die Freigabe."]]
if __name__=='__main__':
 voice=PiperVoice.load(folder/'de_DE-thorsten-high.onnx')
 cfg=SynthesisConfig(length_scale=0.98,noise_scale=.42,noise_w_scale=.46)
 sr=voice.config.sample_rate
 ts=[];clips=[];subs=[]
 def gap(t):
  clips.append(np.zeros(round(t*sr)))
 def now():return sum(len(x) for x in clips)/sr
 for i,scene in enumerate(script):
  ts.append(now());gap(.38 if i else .62)
  for j,words in enumerate(scene):
   spoken=words.replace('G 30','Ge dreißig').replace('Gamma-Stirlingmotor','Gamma Stirling Motor')
   import hashlib
   file=folder/(hashlib.sha1(spoken.encode()).hexdigest()+'.npy')
   if not file.exists():
    x=np.concatenate([c.audio_float_array for c in voice.synthesize(spoken,syn_config=cfg)])
    idx=np.where(abs(x)>.006)[0];x=x[max(0,idx[0]-1300):idx[-1]+2600]
    np.save(file,x)
   x=np.load(file)
   start=now();clips.append(x);subs.append([start,now()+.15,words])
   gap(.24)
  gap(.25)
  print(i,round(now()-ts[-1],2),round(now(),2),flush=True)
 gap(.92);ts.append(now())
 json.dump([ts,subs],open(folder/'times.json','w',encoding='utf8'))
 with wave.open(str(folder/'speech.wav'),'wb') as w:
  w.setparams((1,2,sr,0,'NONE','NONE'))
  w.writeframes((np.concatenate(clips).clip(-1,1)*30000).astype('<i2').tobytes())
