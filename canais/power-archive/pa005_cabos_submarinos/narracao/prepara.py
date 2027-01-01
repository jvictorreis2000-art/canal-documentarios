"""junta as frases com pausas curtas; o vídeo termina em "warning" e recomeça em "In 1959". Gera narracao.wav + palavras.json"""
import os, json, subprocess, numpy as np, soundfile as sf
A = os.path.dirname(os.path.abspath(__file__))+'/'; SR = 48000
TR = [("In 1959,", .03, 1.39, .16), ("a plane dropped a note on a Soviet ship:", 1.61, 3.66, .28), ("you cut four cables.", 4.23, 5.49, .24), ("Stop trawling here.", 5.82, 6.87, .32),
("Then the US Navy came aboard.", 7.46, 9.13, .22), ("Five men. No guns.", 9.49, 10.87, .30), ("The ship sailed on.", 11.33, 12.34, .30),
("Washington said the logbook put it near every break.", 12.99, 15.59, .24), ("Moscow said it did no damage at all.", 15.99, 18.11, .40),
("New Year's Eve, 2025.", 18.76, 20.69, .26), ("Another ship,", 21.14, 21.75, .16), ("in the Gulf of Finland.", 22.03, 23.07, .28), ("This one is dragging its anchor.", 23.58, 25.20, .20), ("For about 130 kilometers.", 25.50, 27.46, .28),
("It crosses nine cables and a gas pipeline.", 27.95, 30.41, .24), ("Two cables are damaged.", 30.80, 31.99, .32), ("But most cable breaks are accidents.", 32.40, 34.27, .18), ("Fishing gear. Anchors.", 34.54, 35.93, .26), ("So how do you prove one wasn't?", 36.38, 37.73, .40),
("Finnish authorities call:", 38.36, 39.63, .18), ("check your anchor.", 39.94, 40.88, .26), ("The ship says it's fine.", 41.31, 42.44, .30), ("The court found it kept dragging for about two more hours.", 42.93, 45.66, .36),
("November 2026.", 46.27, 47.89, .26), ("For sabotage, the captain gets three and a half years.", 48.37, 51.07, .22), ("The bosun, almost three.", 51.46, 52.90, .28), ("Both deny it, and both have appealed.", 53.38, 55.26, .32),
("The judges said they must have known the anchor was down.", 55.77, 58.31, .24), ("So who lowered it?", 58.68, 59.46, .30), ("The charges didn't say it was them.", 59.97, 61.51, .20), ("And the court's statement doesn't say who.", 61.79, 63.57, .32),
("And this wasn't the first ship to get a warning.", 64.07, 66.06, .24)]
PESO = {'1959,': 12, '2025.': 12, '130': 14, '2026.': 12, 'US': 4}
if __name__ == '__main__':
    x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'bruto.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32).copy(); s = lambda a, b: x[int(a*SR):int(b*SR)].copy()
    rms = lambda y: np.sqrt((y[np.abs(y) > .02]**2).mean()); med = np.median([rms(s(a, b)) for _, a, b, _ in TR]); W, out, t = [], [], 0.
    for i, (tx, a, b, pa) in enumerate(TR):
        y = s(max(0, a-.05), b+.08); g = min(1.2, max(.85, med/rms(s(a, b)))); ini = min(a, .05)
        k = int(.012*SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); y *= g
        P = tx.split(); p = [PESO.get(w, len(w.strip('.,:?"'))+1.2) for w in P]; c = t+ini; d0 = len(y)/SR-ini-.08
        for w, q in zip(P, p): d = d0*q/sum(p); W.append([w, round(c, 3), round(c+d, 3), 'n']); c += d
        y = np.concatenate([y, np.zeros(int(max(0, pa-.13)*SR), np.float32)]); out.append(y); t += len(y)/SR
    v = np.concatenate(out); sf.write(A+'narracao.wav', v, SR); json.dump(dict(duracao=len(v)/SR, palavras=W), open(A+'palavras.json', 'w'), indent=0); print(len(v)/SR, len(W))
