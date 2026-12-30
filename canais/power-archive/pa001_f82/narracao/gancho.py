"""Prêmio no começo: copia uma frase já gravada para a abertura (sem gastar créditos). Gera narracao_g.wav e palavras_g.json."""
import json, os, numpy as np, soundfile as sf
A = os.path.dirname(os.path.abspath(__file__))+'/'; v, sr = sf.read(A+'narracao.wav'); d = json.load(open(A+'palavras.json')); P = d['palavras']
i = next(k for k in range(len(P)) if [w[0] for w in P[k:k+3]] == ['the', 'first', 'American']); j = next(k for k in range(i, len(P)) if P[k][0] == 'war.')
a, b = P[i][1]-.02, P[j][2]+.06; t = v[int(a*sr):int(b*sr)].copy(); n = int(.012*sr); r = np.linspace(0, 1, n); r = r[:, None] if t.ndim > 1 else r; t[:n] *= r; t[-n:] *= r[::-1]
ini, pausa = .12, .38; z = lambda s: np.zeros((int(s*sr),)+v.shape[1:]); novo = np.concatenate([z(ini), t, z(pausa), v]); pre = (len(novo)-len(v))/sr
W = [[w[0].capitalize() if k == 0 else w[0], w[1]-a+ini, w[2]-a+ini] for k, w in enumerate(P[i:j+1])]
T = W+[[w[0], w[1]+pre, w[2]+pre] for w in P]; m = novo if novo.ndim == 1 else novo.mean(1); q = int(.02*sr); db = [20*np.log10(np.sqrt((m[k:k+q]**2).mean())+1e-9) for k in range(0, len(m)-q, q)]
for x, y in zip(T, T[1:]):   # depois de pausa, a palavra começa onde a voz volta de verdade
    if y[1]-x[2] < .22: continue
    k = int(y[1]/.02)
    while k*.02 > x[2] and db[k] > -44: k -= 1
    if y[1]-(k+1)*.02 > .06 and k*.02 > x[2]: print(f"  {y[0]} {y[1]:.2f} -> {(k+1)*.02:.2f}"); y[1] = (k+1)*.02
sf.write(A+'narracao_g.wav', novo, sr); json.dump(dict(duracao=len(novo)/sr, n_gancho=len(W), pre=pre, palavras=T), open(A+'palavras_g.json', 'w')); print(f'abertura {pre:.2f}s, total {len(novo)/sr:.2f}s')
