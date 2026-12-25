"""Aperta o ritmo da narração já gravada (sem custo): encurta pausas, corta respiração longa e acelera de leve.
Lê narracao/lento/*.mp3+json (cópia do processado) e grava em narracao/. Mantém pausas longas só nos momentos-chave."""
import json, os, shutil, subprocess, numpy as np, soundfile as sf
P = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../episodios/ep001/narracao')+'/'; SR = 44100
ALVO = 153; MAXT = 1.10
# pausas longas: cena -> {palavra depois da qual vem a pausa (n-ésima ocorrência): segundos}
CHAVE = {1: {('secret...', 1): .42, ('boxes?', 1): .42, ('destroyed.', 1): .6}, 7: {('room.', 1): .8, ('below.', 1): 1.0, ('short.', 1): .8}, 18: {('records.', 2): 1.1}, 19: {('destroyed.', 1): 1.0}}
FRASE = {7: .32, 14: .32, 6: .30, 8: .30}   # vítimas respiram um pouco mais
os.makedirs(P+'lento', exist_ok=True); tot = [0, 0]
for n in [1, 2, *range(4, 20)]:
    b = f'ep001_cena{n:02d}'
    for e in ('.mp3', '.json'):
        if not os.path.exists(P+'lento/'+b+e): shutil.copy(P+b+e, P+'lento/'+b+e)
    J = json.load(open(P+'lento/'+b+'.json')); W = J['palavras']
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',P+'lento/'+b+'.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32)
    h = SR//200; e = np.sqrt(np.convolve(x**2, np.ones(h)/h, 'same')); lim = np.percentile(e, 95)*.11
    out = []; pos = 0; des = 0.; N = []; cont = {}; pior = 0
    for i, w in enumerate(W):
        N.append([w[0], w[1]+des, w[2]+des]); cont[w[0]] = cont.get(w[0], 0)+1
        ult = i+1 == len(W); a = int((w[2]-.03)*SR); f = len(x) if ult else int((W[i+1][1]+.02)*SR)
        if f-a < .08*SR: continue
        # maior trecho baixo (silêncio ou respiração) entre as palavras
        q = np.concatenate([[0], (e[a:f] < lim).astype(int), [0]]); d = np.flatnonzero(np.diff(q)); 
        if not len(d): continue
        k = np.argmax(d[1::2]-d[::2]); s0, s1 = a+d[2*k], a+d[2*k+1]; g = (s1-s0)/SR
        fim = w[0].rstrip('"”')[-1]; alvo = .30 if ult else FRASE.get(n, .24) if fim in '.?!' else .15 if fim in ',:;' else .10
        ch = CHAVE.get(n, {}).get((w[0], cont[w[0]])); alvo = ch if ch else min(alvo, g)
        if abs(g-alvo) < .02: continue
        m = (s0+s1)//2; r = g-alvo
        if r > 0: c0, c1 = int(m-r*SR/2), int(m+r*SR/2); out.append(x[pos:c0]); pos = c1
        else: out += [x[pos:m], np.zeros(int(-r*SR), np.float32)]; pos = m
        des -= r
    out.append(x[pos:]); fx = int(.006*SR); y = []
    for k, s in enumerate(out):
        s = s.copy()
        if len(s) > 2*fx: s[:fx] *= np.linspace(0, 1, fx); s[-fx:] *= np.linspace(1, 0, fx)
        y.append(s)
    y = np.concatenate(y); wpm = len(W)/(len(y)/SR)*60; t = min(MAXT, max(1., (180 if n == 1 else ALVO)/wpm))   # cena 1: vinheta até o segundo 23
    sf.write(P+'t.wav', y, SR); subprocess.run(['ffmpeg','-v','error','-y','-i',P+'t.wav','-af',f'atempo={t:.4f}','-b:a','192k',P+b+'.mp3'], check=True); os.remove(P+'t.wav')
    D = len(y)/SR/t; json.dump({'duracao': round(D, 3), 'palavras': [[a, round(max(0, u)/t, 3), round(v/t, 3)] for a, u, v in N]}, open(P+b+'.json', 'w'))
    assert all(p[1] <= q_[1]+.001 for p, q_ in zip(N, N[1:])), n
    tot[0] += len(W); tot[1] += D; print(f'{n:02d} {J["duracao"]:.1f} -> {D:.1f}s  tempo x{t:.2f}  {len(W)/D*60:.0f} ppm')
print('total', round(tot[1], 1), 's', round(tot[0]/tot[1]*60), 'palavras/min')
