"""Junta o gancho novo ("What if the CIA...?") ao começo da Cena 01, no mesmo volume, dentro de narracao/lento/. Depois rode narracao_ritmo.py."""
import json, os, subprocess, numpy as np, soundfile as sf
P = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../episodios/ep001/narracao')+'/'; SR = 44100
ler = lambda f: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32)
B = P+'lento/ep001_cena01'; J = json.load(open(B+'.json'))
if J['palavras'][0][0] == 'What': raise SystemExit('gancho já está na Cena 01')
T = [('What',.16,.32),('if',.40,.48),('the',.56,.64),('CIA',.72,1.36),('tried',1.44,1.68),('to',1.72,1.76),('erase',1.84,2.24),('its',2.36,2.48),('darkest',2.56,2.96),('secret...',3.04,3.56),('and',4.25,4.32),('missed',4.40,4.60),('a',4.64,4.72),('few',4.80,4.88),('boxes?',4.96,5.58)]
g, x = ler(P+'bruto/ep001_cena01_gancho.mp3'), ler(B+'.mp3')
nivel = lambda a: np.sqrt((a[np.abs(a) > .01]**2).mean())
g = g[int(.12*SR):int(5.66*SR)]*(nivel(x)/nivel(g)); f = int(.03*SR); g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
des = len(g)/SR+.5; y = np.concatenate([g, np.zeros(int(.5*SR), np.float32), x])
sf.write(P+'t.wav', y, SR); subprocess.run(['ffmpeg','-v','error','-y','-i',P+'t.wav','-b:a','192k',B+'.mp3'], check=True); os.remove(P+'t.wav')
json.dump({'duracao': round(len(y)/SR, 3), 'palavras': [[a, round(b-.12, 3), round(c-.12, 3)] for a, b, c in T]+[[a, round(b+des, 3), round(c+des, 3)] for a, b, c in J['palavras']]}, open(B+'.json', 'w'))
print('cena 1 com gancho:', round(len(y)/SR, 2), 's')
