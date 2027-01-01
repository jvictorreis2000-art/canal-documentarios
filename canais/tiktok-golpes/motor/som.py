"""som do vídeo, tudo sintetizado aqui. uso: python3 som.py PASTA SAIDA.mp4"""
import sys, json, subprocess, numpy as np, soundfile as sf
P, OUT = sys.argv[1].rstrip('/'), sys.argv[2]; SR = 48000; V, sr = sf.read(P+'/narracao/narracao.wav'); V = V if V.ndim == 1 else V.mean(1)
assert sr == SR, sr
NQ = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', P+'/render/mudo.mp4'], capture_output=True, text=True).stdout.strip(',\n')); n0 = round(NQ/30*SR); N = n0+SR
T = lambda d: np.arange(int(d*SR))/SR; db = lambda x: 10**(x/20); rng = np.random.default_rng(1)
def soma(m, x, t): i = int(t*SR); x = x[:max(0, len(m)-i)]; m[i:i+len(x)] += x
def nota(f, d, q=6, h=((1, 1), (2, .3), (3, .12))): t = T(d); return sum(a*np.sin(2*np.pi*f*k*t) for k, a in h)*np.exp(-t*q)*np.minimum(1, t/.004)
def sopro(d, a, b): # whoosh macio
    x = np.cumsum(rng.normal(0, 1, int(d*SR))); x -= np.convolve(x, np.ones(400)/400, 'same'); t = T(d)/d; x = np.convolve(x, np.ones(9)/9, 'same'); return x/np.abs(x).max()*np.sin(np.pi*t**.7)**2
def grave(f=70, d=.35): t = T(d); return np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*40)))/SR)*np.exp(-t*12)
def vibra(): t = T(.42); return np.tanh(2*np.sin(2*np.pi*165*t))*(.6+.4*np.sin(2*np.pi*27*t))*np.minimum(1, t/.02)*np.minimum(1, (.42-t)/.05)*.5
def junta(*l): n = max(int(t*SR)+len(x) for t, x in l); m = np.zeros(n); [soma(m, x, t) for t, x in l]; return m
S = dict(vibra=(vibra(), -17), notif=(junta((0, nota(880, .5)), (.11, nota(1318, .6))), -19), chega=(junta((0, nota(740, .16, 24)), (.05, nota(990, .18, 24))), -23), envia=(nota(520, .14, 28), -25), abre=(sopro(.3, 0, 0), -21), pop=(nota(620, .12, 34), -20),
         bate=(junta((0, grave()), (0, nota(196, .25, 16))), -11), marca=(junta((0, grave(95, .2)), (.03, nota(1046, .22, 18))), -15), errado=(junta((0, nota(233, .2, 9, ((1, 1), (2, .5), (3, .4)))), (.16, nota(185, .35, 8, ((1, 1), (2, .5), (3, .4))))), -17),
         foto=(junta((0, sopro(.06, 0, 0)), (.05, sopro(.09, 0, 0))), -19), ocupado=(junta((0, nota(425, .22, 1, ((1, 1),))), (.34, nota(425, .22, 1, ((1, 1),)))), -25), certo=(junta((0, nota(784, .3)), (.1, nota(1046, .5))), -18), liga=(junta((0, nota(425, .8, 1.2, ((1, 1),)))), -25), para=(nota(110, .6, 6), -14))
fx = np.zeros(N)
for t, s in json.load(open(P+'/render/eventos.json')): x, g = S[s]; soma(fx, x/np.abs(x).max()*db(g), max(0, t))
# base: baixo dedilhado e estalo leve, 104 bpm, some nas paradas
b = 60/104; m = np.zeros(N); L = [55, 0, 55, 65.4, 0, 55, 49, 0]*1; i = 0
while i*b/2 < N/SR-1: t = i*b/2; f = L[i % 8]*(1 if (i//32) % 2 == 0 else 1.1225); f and soma(m, nota(f, .5, 7, ((1, 1), (2, .6), (3, .25), (4, .1)))*.5, t); (i % 4 == 2) and soma(m, nota(1400, .05, 90)*.07, t); (i % 16 == 11) and soma(m, nota(f*4 or 220, .5, 8)*.10, t); i += 1
g = np.ones(N)
for t, s in json.load(open(P+'/render/eventos.json')):
    if s == 'para': g[int(t*SR):int((t+1.1)*SR)] = 0
k = int(.03*SR); g = np.convolve(g, np.ones(k)/k, 'same'); v = np.zeros(N); rms = np.sqrt((V[np.abs(V) > .02]**2).mean()); soma(v, V/rms*db(-17), 0)
mx = v+fx+m/np.abs(m).max()*db(-25)*1.6*g; mx[:SR] += mx[n0:n0+SR]*np.linspace(1, 0, SR); mx = np.tanh(mx[:n0]*1.05)
sf.write(P+'/render/som.wav', np.stack([mx, mx], 1), SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', P+'/render/mudo.mp4', '-i', P+'/render/som.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '48000', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True); print('pronto', NQ)
