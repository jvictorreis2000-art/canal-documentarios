"""alinha as palavras pelas pausas da narração, encaixa as duas falas reais de Williams e corta o fim (o vídeo repete). Gera narracao.wav + palavras.json"""
import os, json, subprocess, re, numpy as np, soundfile as sf
A = os.path.dirname(os.path.abspath(__file__))+'/'; SR = 48000
def ler(p, ss=0, t=None):
    c = ['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-']; return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()
# cada linha = um trecho entre pausas; (escrito na tela, falado) quando diferem
TR = ["A shell hits his Navy jet.", "The hydraulics are gone.", "Much of that day stayed classified for decades.", "So how do we know what happened?", "November 1952.", "The Korean War.", "Royce Williams flies an F9F Panther, protecting American ships.", "Seven MiG-15s appear.", "By his account, he hits one.", "Then comes that shell.", "Heading back, he says, American ships fire on him by mistake.", "He lands anyway.", "The next day, his crew finds 263 holes in the aircraft.", "Surviving wasn't the strangest part.", "An admiral orders him into a meeting.", "He stays silent for more than fifty years.", "The first person he tells:", "his wife.", "In 2026, the Navy secretary cites confirmation that Soviet pilots were involved.", "His Medal of Honor citation: three MiGs destroyed, a fourth severely damaged.", "The Navy's own films say four.", "The count is disputed.", "The fight is on record.", "And he finally got to describe the moment a shell hits his Navy jet."]
D2 = (3.27, 7.24)   # trecho exato da segunda fala no clipe
PESO = {'1952.': 21, 'F9F': 10, 'MiG-15s': 11, '263': 24, '2026,': 14}
if __name__ == '__main__':
    x = ler(A+'bruto.mp3'); q = 480; db = np.array([20*np.log10(np.sqrt((x[i:i+q*2]**2).mean())+1e-9) for i in range(0, len(x)-q*2, q)]); som = db > -44; S = []; i = 0
    while i < len(som):
        if som[i]:
            j = i
            while j < len(som) and som[j:j+20].any(): j += 1
            if j-i > 8: S.append((i*.01, j*.01))
            i = j
        i += 1
    for k in (24, 23, 11, 8):                          # pausas curtas dentro da mesma frase
        if k == 24: S[21:24] = [(S[21][0], S[23][1])]
        elif k == 11: S[11:13] = [(S[11][0], S[12][1])]
        elif k == 8: S[8:10] = [(S[8][0], S[9][1])]
    assert len(S) == len(TR), (len(S), len(TR)); FIM = 61.55; corte = lambda a, b: x[int(a*SR):int(b*SR)]
    peso = lambda w: PESO.get(w, len(w.strip('.,:?'))+1.2)
    def pal(txt, a, b, quem='n'):
        P = txt.split(); T = sum(map(peso, P)); t = a; o = []
        for w in P: d = (b-a)*peso(w)/T; o.append([w, round(t, 3), round(t+d, 3), quem]); t += d
        return o
    rms = lambda y: np.sqrt((y[np.abs(y) > .02]**2).mean()); alvo = rms(x)
    med = float(np.median([rms(corte(a, b)) for a, b in S]))
    F = [(ler(A+'../clipes/w1_seis.mp4', 4.47, 2.72), "So I'm now alone with six.", 8), (ler(A+'../clipes/w2_ordem.mp4', D2[0], D2[1]-D2[0]), "Now what I'm about to tell you, you're not gonna be able to tell anybody ever.", 14)]
    out, W, CL, t = [], [], {}, 0.; pos = 0.; FR = {}
    for k, (a, b) in enumerate(S):
        if k == len(S)-1: b = FIM
        g = min(1., 1.25*med/rms(corte(a, b))); x[int(a*SR):int(b*SR)] *= g      # frase alta demais desce para perto das outras
        ini = pos; prox = S[k+1][0]-.03 if k+1 < len(S) else FIM
        W += pal(TR[k] if k < len(S)-1 else 'And he finally got to describe the moment', a-ini+t, b-ini+t); FR[k] = round(a-ini+t, 3)
        out.append(corte(ini, prox)); t += len(out[-1])/SR; pos = prox
        for y, txt, dep in F:
            if dep != k: continue
            y = y*(alvo/rms(y)); n = int(.04*SR); r = np.linspace(0, 1, n); y[:n] *= r; y[-n:] *= r[::-1]; L = len(y)/SR
            CL[f'd{len(CL)+1}'] = [round(t, 3), round(t+L, 3)]; W += pal(txt, t+.03, t+L-.1, 'w'); out += [y, np.zeros(int(.22*SR), np.float32)]; t += L+.22
    v = np.concatenate(out); sf.write(A+'narracao.wav', v, SR); json.dump(dict(duracao=len(v)/SR, palavras=W, frases=FR, depoimento=CL), open(A+'palavras.json', 'w'), indent=0)
    print(len(v)/SR, CL, FR); assert all(p[1] <= q[1]+1e-6 for p, q in zip(W, W[1:]))
