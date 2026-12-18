from pathlib import Path
import numpy as np,wave,subprocess as sp,json
import imageio_ffmpeg as ff
from math import *
folder=Path('tmp/film')
T,subs=json.loads((folder/'times.json').read_text())
ffmpeg=ff.get_ffmpeg_exe()
length=round(T[-1]*30)/30
file=Path('output/G30-Lehrvideo.mp4')
sr=48000
def music():
 buffer=np.zeros((round(length*sr),2))
 def note(start,dur,midi,gain,pan=0,pad=False):
  f=440*2**((midi-69)/12)
  i=round(start*sr);x=buffer[i:i+round(sr*dur)]
  t=np.arange(len(x))/sr;p=2*pi*f*t
  env=np.minimum(1,(dur-t)/.35)
  if pad:
   env*=np.minimum(1,t/.85)*np.minimum(1,(dur-t)/1.9)
   s=.6*np.sin(p+.32*np.sin(3*t))+.37*np.sin(p*1.003)+.09*np.sin(2*p)
  else:
   env*=(1-np.exp(-65*t))*np.exp(-2.2*t)
   s=np.sin(p+.25*np.exp(-4*t)*np.sin(p*2))+.28*np.sin(2.001*p)*np.exp(-2*t)+.12*np.sin(3.005*p)
  x+=((s*env*gain)[:,None])*np.array([1-pan,1+pan])
 chords=[[38,45,54,61,64],[35,42,50,57,62],[31,38,47,54,57],[33,40,52,59,61],
         [35,42,50,54,61],[31,38,47,54,62],[38,45,52,57,66],[33,40,49,57,59]]
 for j in range(25):
  chord=chords[j%8];start=j*4
  for h,n in enumerate(chord):note(start+.025*h,5.9,n,[.44,.23,.17,.12,.08][h],.22*(-1)**h,True)
  order=([2,4,3,1],[1,2,4,3],[2,3,4,2],[3,4,3,2])[j%4]
  for h,m in enumerate(order):
   if j%3==1 and h==2:continue
   note(start+[.03,1.52,2.02,3.52][h],2.3,chord[m]+(12 if m<3 else 0),[.43,.2,.3,.16][h],.33*(-1)**h)
 for j,n in enumerate([38,45,54,61,64,69]):note(100+.08*j,4.4,n,.4 if j<3 else .2,.2*(-1)**j,True)
 for start in [0,T[6],T[13],100]:
  for j,n in enumerate([62,69,76]):note(start+.22*j,2.8,n,.38-j*.05,.15*(-1)**j)
 for d,a in [(.29,.19),(.54,.13),(.81,.08)]:
  n=round(d*sr);buffer[n:]+=a*buffer[:-n,::-1]
 buffer*=np.clip((length-np.arange(len(buffer))/sr)/1.8,0,1)[:,None]
 buffer*=.018/np.sqrt(np.mean(buffer**2))
 with wave.open(str(folder/'music.wav'),'wb') as w:
  w.setparams((2,2,sr,0,'NONE','NONE'));w.writeframes((buffer*32767).astype('<i2').tobytes())
def captions():
 def stamp(t):
  ms=round(t*1000);return '00:%02d:%02d,%03d'%(ms//60000,ms//1000%60,ms%1000)
 entries=[]
 def cue(a,b,s):
  hints={'Wandert der Verdränger':'nach rechts,','strömt die Luft':'Ringspalt','Über einen Kanal':'dieser Druck','den Arbeitskolben':'schiebt','Jetzt schiebt':'die Luft','Sie kühlt ab':'und der','Über das Pleuel':'der Arbeitskolben','Das Schwungrad':'und trägt','Nach dem Aushärten die':'die Buchsen','Den Erhitzer':'abdichten','mit der geschlossenen':'voran','Das Schwungrad mittig':'auf der Welle','Von vorn':'der hintere','Block und Lagerböcke':'mit trockenen','So eilt':'um neunzig'}
  hint=next((v for k,v in reversed(list(hints.items())) if s.startswith(k) and v in s),None)
  if hint and len(s)>44:
   s=s.replace(' '+hint,'\n'+hint)
  elif len(s)>44:
   best=min([i for i,k in enumerate(s) if k==' '],key=lambda i:abs(i-len(s)/2)-(4 if s[i-1] in '.,' else 0))
   s=s[:best]+'\n'+s[best+1:]
  entries.append(f'{len(entries)+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n')
 for a,b,words in subs:
  if len(words)>77:
   breakpoints=[i for i in range(len(words)) if words[i]==' ' and (words[i-1] in ',.' or words[i:i+5]==' und ' or words[i:i+5]==' mit ' or words[i:i+5]==' den ' or words[i:i+6]==' durch ')]
   k=min(breakpoints,key=lambda i:abs(i-len(words)/2)) if breakpoints else words.find(' ',len(words)//2)
   if words.startswith('Wandert der'):k=words.index(' strömt')
   if words.startswith('Über einen'):k=words.index(' auf den')
   split=a+(b-a)*k/len(words)
   cue(a,split-.03,words[:k]);cue(split,b,words[k+1:])
  else:cue(a,b,words)
 file.with_suffix('.srt').write_text(''.join(entries),encoding='utf8')
 ch=['Gamma-Stirlingmotor G 30','Erhitzer und Kühlblock','Verdränger und Ringspalt','Arbeitskolben und Expansion','Abkühlung und Verdichtung','Pleuel und Schwungrad','Montage 1 · Kühlblock','Montage 2 · Gleit- und Dichtprobe','Montage 3 · Verdränger und Erhitzer','Montage 4 · Pleuel und Kolben','Montage 5 · Schwungrad und Lager','Montage 6 · Phasenlage','Montage 7 · Baugruppen ausrichten','Kaltprüfung']
 meta=';FFMETADATA1\ntitle=G 30 · Gamma-Stirlingmotor – Funktion und Montage\n'
 for i,title in enumerate(ch):
  meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(T[i]*1000)}\nEND={round(T[i+1]*1000)}\ntitle={title}\n'
 (folder/'chapters.txt').write_text(meta,encoding='utf8')
def encode():
 cmd=[ffmpeg,'-y','-loglevel','warning','-f','concat','-safe','0','-i',str(folder/'clips.txt'),'-i',str(folder/'speech.wav'),'-i',str(folder/'music.wav'),'-i',str(file.with_suffix('.srt')),'-i',str(folder/'chapters.txt'),'-filter_complex','[1:a]aformat=sample_fmts=fltp,highpass=f=68,aresample=48000,pan=stereo|c0=c0|c1=c0,loudnorm=I=-16:TP=-2.2:LRA=7,aresample=48000[voice];[voice][2:a]amix=inputs=2:duration=first:normalize=0:weights=1 0.69,alimiter=limit=0.90:level=0:latency=1[out]','-map','0:v:0','-map','[out]','-map','3:0','-map_metadata','4','-map_chapters','4','-c:v','copy','-c:a','aac','-b:a','192k','-c:s','mov_text','-metadata:s:a:0','language=deu','-metadata:s:s:0','language=deu','-disposition:s:0','0','-movflags','+faststart',str(file)]
 sp.run(cmd,check=True)
if __name__=='__main__':music();captions();encode()

