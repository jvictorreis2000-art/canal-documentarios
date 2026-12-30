"""insere a frase da confirmação oficial de 1953 depois de 'victory of the war.' → narracao_4.wav e palavras_4.json"""
import json, os, subprocess, numpy as np, soundfile as sf
A = os.path.dirname(os.path.abspath(__file__))+'/'; v, sr = sf.read(A+'narracao_g.wav'); d = json.load(open(A+'palavras_g.json')); P = d['palavras']; v = v if v.ndim == 1 else v.mean(1)
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'prova.mp3','-ac','1','-ar',str(sr),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32).astype(float)
W = [['In',0,.16],['1953,',.24,1.6],['the',1.68,1.76],['Air',1.88,2.],['Force',2.16,2.32],['reviewed',2.52,2.8],['the',2.853,2.907],['testimony',2.96,3.6],['and',3.68,3.76],['made',3.84,3.92],['it',3.96,4.],['official:',4.08,4.96],['Lieutenant',5.04,5.44],['William',5.52,5.76],['Hudson',5.84,6.24],['got',6.4,6.56],['there',6.68,6.8],['first.',7.04,7.44]]
q = int(.02*sr); e = np.array([np.sqrt((x[k:k+q]**2).mean()) for k in range(0, len(x)-q, q)]); on = np.where(e > e.max()*.03)[0]; a, b = max(0, on[0]*.02-.03), on[-1]*.02+.1; x = x[int(a*sr):int(b*sr)].copy()
rms = lambda y: np.sqrt((y[np.abs(y) > .02]**2).mean()); x *= rms(v)/rms(x); n = int(.01*sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
i = next(k for k in range(d['n_gancho'], len(P)) if P[k][0] == 'war.'); t = P[i][2]+.12; z = np.zeros(int(.25*sr)); t0 = t+.25; ins = np.concatenate([z, x, z*0]); dt = len(ins)/sr
N = P[:i+1]+[[w, max(0, s-a)+t0, f-a+t0] for w, s, f in W]+[[w, s+dt, f+dt] for w, s, f in P[i+1:]]
v = np.concatenate([v[:int(t*sr)], ins, v[int(t*sr):]]); sf.write(A+'narracao_4.wav', v, sr); json.dump(dict(d, duracao=len(v)/sr, palavras=N), open(A+'palavras_4.json', 'w')); print(f'{len(v)/sr:.2f}s, frase em {t0:.2f}')
assert all(p[1] < r[1] for p, r in zip(N, N[1:]))
