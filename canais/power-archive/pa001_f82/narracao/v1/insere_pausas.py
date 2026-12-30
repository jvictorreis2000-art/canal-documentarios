"""Insere respiros na narração bruta e gera narracao.wav + palavras.json. As palavras vêm do alinhamento do ElevenLabs."""
import json,subprocess,numpy as np,soundfile as sf,os
P=os.path.dirname(os.path.abspath(__file__))+'/'; SR=48000
W=json.load(open(P+'palavras_brutas.json'))
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',P+'bruto.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
PAUSA={'real.':.35,'airplane.':.35,'design.':.4,'fight.':.5,'hours.':.55,'war.':.4,'quantity.':.5}
h=480; e=np.sqrt(np.convolve(x**2,np.ones(h)/h,'same')); out=[]; pos=0; d=0.; N=[]
for i,(w,a,b) in enumerate(W):
    N.append([w,round(a+d,3),round(b+d,3)])
    if w in PAUSA and i+1<len(W):
        n=W[i+1][1]; lo,hi=int((n-.32)*SR),int((n+.02)*SR); c=lo+int(np.argmin(e[lo:hi])); out+=[x[pos:c],np.zeros(int(PAUSA[w]*SR),np.float32)]; pos=c; d+=PAUSA[w]; print(w,round(c/SR,2),'nível',round(20*np.log10(e[c]+1e-9)))
out.append(x[pos:]); y=np.concatenate(out); f=int(.02*SR); y[-f:]*=np.linspace(1,0,f); sf.write(P+'narracao.wav',y,SR); json.dump({'duracao':len(y)/SR,'palavras':N},open(P+'palavras.json','w')); print(len(y)/SR)
