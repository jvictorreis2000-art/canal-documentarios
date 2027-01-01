"""junta as frases com pausas curtas, reforça o "Russian" da abertura com o da última frase e corta o fim em "even though" (o vídeo repete). Gera narracao.wav + palavras.json"""
import os, json, subprocess, numpy as np, soundfile as sf
A = os.path.dirname(os.path.abspath(__file__))+'/'; SR = 48000
# (texto, início, fim no áudio bruto, pausa depois)
TR = [("Russian inspectors used to land in America,", .04, 2.25, .15), ("pick a nuclear missile, and count the warheads.", 2.44, 4.70, .26), ("Americans did the same in Russia.", 5.16, 6.83, .28),
("The deal was called New START.", 7.25, 8.83, .26), ("The limit:", 9.30, 9.68, .24), ("1,550 deployed warheads each.", 10.18, 12.88, .32),
("The rules were strange.", 13.46, 14.60, .22), ("At least 32 hours' notice.", 14.92, 16.58, .24), ("But the inspectors named the base only after they landed.", 16.98, 19.57, .30), ("The hosts could cover every warhead.", 20.04, 21.93, .22), ("But they couldn't hide the number.", 22.26, 23.44, .36),
("Then,", 23.81, 24.23, .22), ("2020.", 24.55, 25.23, .26), ("The pandemic stops the visits.", 25.61, 27.15, .22), ("They never come back.", 27.46, 28.35, .34),
("In 2023, Putin suspends Russia's part.", 28.93, 31.63, .24), ("Washington starts holding back data too.", 32.12, 34.00, .28), ("And on February 5, 2026, the treaty runs out.", 34.45, 37.63, .40),
("Days later, Russia says it will respect the old limits, as long as America does.", 38.20, 42.10, .28), ("Nobody goes in to check.", 42.57, 43.68, .40),
("And China?", 44.10, 44.95, .22), ("About 620 warheads, by independent estimates.", 45.24, 48.26, .22), ("It was never in the deal.", 48.55, 49.69, .32),
("In November 2026, Trump,", 50.18, 52.14, .13), ("Xi and Putin promise talks on nuclear risk.", 52.30, 54.89, .26), ("They announce no new limit.", 55.32, 56.64, .30),
("Satellites can still spot a missile silo.", 57.05, 59.22, .22), ("They can't see how many warheads are inside.", 59.53, 61.43, .34), ("So who's counting now?", 61.83, 62.79, .26), ("Nobody from the other side,", 63.20, 64.56, .06), ("even though", 64.62, 65.05, 0)]
PESO = {'1,550': 20, '32': 8, '2020.': 10, '2023,': 13, '2026,': 13, '5,': 5, '620': 14}
if __name__ == '__main__':
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'bruto.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32).copy(); s = lambda a, b: x[int(a*SR):int(b*SR)].copy()
    rms = lambda y: np.sqrt((y[np.abs(y) > .02]**2).mean()); med = np.median([rms(s(a, b)) for _, a, b, _ in TR]); W, out, t = [], [], 0.
    for i, (tx, a, b, pa) in enumerate(TR):
        y = s(max(0, a-.05), b+.06 if i < len(TR)-1 else b); g = min(1.2, max(.85, med/rms(s(a, b)))); ini = min(a, .05)
        if i == 0: k = 240; r, o = s(65.07, 65.225), s(.20, b+.06); w = np.linspace(0, 1, k); y = np.concatenate([r[:-k], r[-k:]*(1-w)+o[:k]*w, o[k:]]); ini = 0.
        k = int(.012*SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); y *= g
        P = tx.split(); p = [PESO.get(w, len(w.strip('.,:?"'))+1.2) for w in P]; c = t+ini; d0 = len(y)/SR-ini-(.06 if i < len(TR)-1 else 0)
        for w, q in zip(P, p): d = d0*q/sum(p); W.append([w, round(c, 3), round(c+d, 3), 'n']); c += d
        y = np.concatenate([y, np.zeros(int(max(0, pa-.11)*SR), np.float32)]); out.append(y); t += len(y)/SR
    v = np.concatenate(out); sf.write(A+'narracao.wav', v, SR); json.dump(dict(duracao=len(v)/SR, palavras=W), open(A+'palavras.json', 'w'), indent=0); print(len(v)/SR, len(W))
