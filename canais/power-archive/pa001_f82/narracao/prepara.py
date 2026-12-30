"""voz v2 (mais próxima do Victor): alinha o começo das frases ao som real e gera narracao.wav + palavras.json. Depois rodar gancho.py"""
import json, subprocess, re, os, numpy as np, soundfile as sf
P = os.path.dirname(os.path.abspath(__file__))+'/'; SR = 48000; W = json.load(open(P+'palavras_brutas_v2.json'))
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',P+'bruto_v2.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32)
r = subprocess.run(['ffmpeg','-hide_banner','-i',P+'bruto_v2.mp3','-af','silencedetect=n=-42dB:d=0.15','-f','null','-'], capture_output=True, text=True).stderr
SI = list(zip(map(float, re.findall(r'silence_start: ([\d.]+)', r)), map(float, re.findall(r'silence_end: ([\d.]+)', r))))
for i in range(1, len(W)):
    if W[i-1][0][-1] not in '.,?': continue
    c = [(abs(b-W[i][1]), a, b) for a, b in SI if abs(b-W[i][1]) < .4]
    if c: _, a, b = min(c); W[i][1] = round(b-.02, 3); W[i-1][2] = round(min(W[i-1][2], a+.05), 3); W[i][2] = max(W[i][2], W[i][1]+.06)
sf.write(P+'narracao.wav', x, SR); json.dump(dict(duracao=len(x)/SR, palavras=W), open(P+'palavras.json', 'w'))
assert all(a[1] < b[1] for a, b in zip(W, W[1:])); print(len(W), len(x)/SR)
