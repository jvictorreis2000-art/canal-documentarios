"""corta respiros, acerta pausas e calcula o tempo de cada palavra. uso: python3 voz.py PASTA  (lê narracao/bruto.mp3 e narracao/fala.txt)
Acha os silêncios e encaixa cada trecho entre pontuações no pedaço de áudio de duração mais provável (programação dinâmica)."""
import sys, re, json, subprocess, numpy as np, soundfile as sf
P = sys.argv[1].rstrip('/')+'/narracao/'; SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P+'bruto.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
q = int(.01*SR); e = np.sqrt((x[:len(x)//q*q].reshape(-1, q)**2).mean(1)); L = 20*np.log10(e+1e-6); lim = np.percentile(L, 90)-27; on = L > lim
# tampa buracos curtos (consoantes) e joga fora estalos
def runs(b): d = np.flatnonzero(np.diff(np.r_[0, b.astype(int), 0])); return list(zip(d[::2], d[1::2]))
for a, b in runs(~on):
    if b-a < 9: on[a:b] = True
for a, b in runs(on):
    if b-a < 5: on[a:b] = False
SG = [(a/100, b/100) for a, b in runs(on)]
TX = open(P+'fala.txt').read().split(); FR, at = [], []
for w in TX:
    at.append(w)
    if re.search(r'[.,?!:…]["”]?$', w): FR.append(at); at = []
if at: FR.append(at)
pz = lambda w: {'oitenta': 6, 'MED.': 7, 'Pix': 3.5, 'Pix,': 3.5}.get(w, max(2, len(re.sub(r'\W', '', w))))+.8
E = np.array([sum(map(pz, f)) for f in FR]); tot = sum(b-a for a, b in SG); E = E/E.sum()*tot; n, m = len(FR), len(SG)
# estados: k trechos de texto em j pedaços de áudio; cada passo junta 1..4 textos em 1..4 pedaços
C = np.full((n+1, m+1), 1e9); C[0, 0] = 0; B = {}
for i in range(n):
    for j in range(m):
        if C[i, j] > 1e8: continue
        for a in range(1, 5):
            for b in range(1, 5):
                if i+a > n or j+b > m or (a > 1 and b > 1): continue
                d = SG[j+b-1][1]-SG[j][0]-sum(max(0, SG[k+1][0]-SG[k][1]-.08) for k in range(j, j+b-1)); ex = E[i:i+a].sum(); forte = sum(f[-1].strip('"”')[-1] in '.?!…' for f in FR[i:i+a-1]); c = C[i, j]+abs(np.log(d/ex))**2*min(ex, 2.)*4+.12*(a-1)+.9*forte+.10*(b-1)+sum(.5*max(0, SG[k+1][0]-SG[k][1]-.2) for k in range(j, j+b-1))
                if c < C[i+a, j+b]: C[i+a, j+b] = c; B[i+a, j+b] = (i, j)
i, j = n, m; U = []
while i: a, b = B[i, j]; U.append((sum(FR[a:i], []), SG[b][0], SG[j-1][1])); i, j = a, b
U = U[::-1]; out, W, t = [], [], .0
for k, (ws, a, b) in enumerate(U):
    u = ws[-1].strip('"”')[-1]; pa = {'.': .24, '?': .34, '!': .26, '…': .22}.get(u, .10 if u in ',:' else .05); i0, i1 = int(max(0, a-.05)*SR), int((b+.07)*SR); y = x[i0:i1].copy(); f = int(.012*SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); d0 = b-a; p = [pz(w) for w in ws]; c = t+(a-i0/SR)
    for w, r in zip(ws, p): W.append([w, round(c, 3), round(c+d0*r/sum(p), 3), 'n']); c += d0*r/sum(p)
    y = np.concatenate([y, np.zeros(int(pa*SR), np.float32)]); out.append(y); t += len(y)/SR; print(f'{a:6.2f} {b:6.2f} {(b-a)/sum(p)*1000:4.0f}', ' '.join(ws))
v = np.concatenate(out); sf.write(P+'narracao.wav', v, SR); json.dump({'duracao': len(v)/SR, 'palavras': W}, open(P+'palavras.json', 'w'), ensure_ascii=False); print('antes', round(len(x)/SR, 1), 'depois', round(len(v)/SR, 1), 'pedaços', m, 'trechos', n, 'custo', round(C[n, m], 1))
