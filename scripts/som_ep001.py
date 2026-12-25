"""Mixagem do EP001. 48 kHz estéreo. Voz + trilha original contínua + efeitos presos às mudanças de tela.
Nada de ruído constante: sem ambientes em laço e sem chiado."""
import sys, os, subprocess, json, functools
import numpy as np
from scipy.signal import butter, sosfiltfilt
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); EP = RAIZ+'/episodios/ep001/'; SR = 48000
sys.path.insert(0, RAIZ+'/scripts')
@functools.lru_cache(None)
def ler(p):
    b = subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac','2','-f','f32le','-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10**(x/20)
def rms(a): return np.sqrt((a**2).mean()+1e-12)
def corta(a, f, tipo='low', o=4): return sosfiltfilt(butter(o, f, tipo, fs=SR, output='sos'), a, axis=0)
@functools.lru_cache(None)
def sfx(nome): return corta(ler(f'{RAIZ}/assets/sfx/{nome}.mp3'), 7000)   # agudos cortados: sem chiado
def narr(n): return ler(f'{EP}narracao/ep001_cena{n:02d}.mp3')
def borda(a, ini, fim):
    a = a.copy(); i, f = min(len(a), int(ini*SR)), min(len(a), int(fim*SR))
    if i: a[:i] *= np.linspace(0, 1, i)[:, None]
    if f: a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a
def soma(m, a, t):
    i = int(t*SR); s = max(0, -i); i = max(0, i); n = min(len(a)-s, len(m)-i)
    if n > 0: m[i:i+n] += a[s:s+n]
def suave(x, seg):
    n = max(1, int(seg*SR)); c = np.cumsum(np.concatenate([np.zeros(n), x, np.zeros(1)])); return ((c[n:]-c[:-n])/n)[:len(x)]
def voz_ok(a): return a*(db(-20)/rms(a[np.abs(a).max(1) > db(-40)]))   # voz sempre em -20 dB

# ---------- efeitos ----------
@functools.lru_cache(None)
def clique():
    t = np.arange(int(.09*SR))/SR; x = np.sin(2*np.pi*620*t)*np.exp(-t*85)+.5*np.sin(2*np.pi*1450*t)*np.exp(-t*160)+.8*np.sin(2*np.pi*140*t)*np.exp(-t*60)
    return np.stack([x, x], 1)*np.minimum(1, t/.001)[:, None]
@functools.lru_cache(None)
def som_pop():
    t = np.arange(int(.11*SR))/SR; f = 380+520*np.minimum(1, t/.05); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*38)
    return np.stack([x, x], 1)*np.minimum(1, t/.003)[:, None]
@functools.lru_cache(None)
def som_glitch():
    t = np.arange(int(.2*SR))/SR; r = np.random.default_rng(4); k = np.repeat(r.random(20), len(t)//20+1)[:len(t)]; x = np.sign(np.sin(2*np.pi*(70+320*k)*t))*(k > .35)*.6; x = corta(np.stack([x, x], 1), 3200); return x*np.minimum(1, (t[-1]-t)/.03)[:, None]
@functools.lru_cache(None)
def som_filme():
    t = np.arange(int(.8*SR))/SR; r = np.random.default_rng(6); x = corta(np.stack([r.normal(0, 1, len(t))]*2, 1), 900); x += .5*np.sin(2*np.pi*(180-120*t/.8)*t)[:, None]*x.std(); return x*(np.sin(np.pi*t/.8)**2)[:, None]
SINT = {'*': clique, '*pop': som_pop, '*glitch': som_glitch, '*filme': som_filme}
# tipo -> (variações de arquivo, pico dB, duração máxima, prioridade)
FX = {'impacto': (['impacto_grave_1', 'impacto_grave_2'], -10, 3, 5), 'impacto_leve': (['impacto_grave_2'], -17, 2, 4), 'rasgo': (['papel_estalo_1'], -15, 1, 6), 'telefone': (['telefone_antigo_1'], -20, 1.6, 6),
      'fita': (['fita_chiado_1'], -44, 2.4, 6), 'maquina': (['maquina_escrever_1'], -22, 1.2, 4), 'whoosh': (['whoosh_transicao_1', 'whoosh_transicao_2'], -21, 1.2, 3), 'papel': (['papel_folhear_1', 'papel_folhear_2'], -23, .9, 2),
      'zoom': (['whoosh_transicao_2'], -28, .7, 1), 'contagem': (['maquina_escrever_2'], -27, 1.6, 2), 'clique': (['*'], -24, .1, 1),
      'pop': (['*pop'], -21, .12, 4), 'glitch': (['*glitch'], -21, .2, 4), 'filme': (['*filme'], -24, .8, 4), 'carimbo': (['impacto_grave_1'], -12, 1.6, 6)}
def escolhe(ev, cortes=(), dur=0):
    """limpa excesso (leves com 3,2 s de folga, alvo de um acento a cada 5 a 8 s) e garante um acento a cada 8 s no máximo, sempre num corte"""
    ev = [e for e in ev if -.2 <= e[0]]; fica = []
    for t, k in sorted(ev, key=lambda e: -FX[e[1]][3]):
        p = FX[k][3]
        if all(abs(t-u) > (3.2 if p < 4 else .02) or (p >= 5 and FX[v][3] >= 5 and v != k) for u, v in fica): fica.append((t, k))
    fica.sort(); lim = [0]+[t for t, _ in fica]+[dur]
    for a, b in zip(lim, lim[1:]):
        while b-a > 7:
            c = [x for x in cortes if a+3 < x < min(b-1.5, a+7)]
            if not c: break
            a = c[-1]; fica.append((a, 'zoom'))
    return sorted(fica)
def efeitos(ev, N):
    fx = np.zeros((N, 2)); cont = {}
    for t, k in ev:
        arq, pico, L, _ = FX[k]; i = cont.get(k, 0); cont[k] = i+1
        x = SINT[arq[0]]() if arq[0][0] == '*' else sfx(arq[i % len(arq)])
        if k == 'fita': x = corta(x, 3500)
        a = np.abs(x).max(1); s = np.argmax(a > a.max()*.05) if k in ('papel', 'clique', 'maquina', 'contagem', 'telefone', 'rasgo') else 0   # começa no som, não no silêncio
        x = x[max(0, s-200):][:int(L*SR)]; x = borda(x*(db(pico)/np.abs(x).max()), .002, min(.35, L/2))
        if k in ('whoosh', 'zoom'): t -= np.argmax(suave(np.abs(x).max(1), .05))/SR-.05     # pico do whoosh no corte
        soma(fx, x, t)
    return fx

# ---------- trilha ----------
TEMA = {0: 't1_tensao', 1: 't3_luto', 2: 't2_investigacao', 3: 't3_luto', 4: 't2_investigacao', 5: 't4_final', 6: 't3_luto'}
INI = {'t1_tensao': 0, 't2_investigacao': 20, 't3_luto': 25, 't4_final': 0}
DADOS = {5, 12, 15, 18}      # cenas cheias de dados: trilha 3 dB mais baixa
@functools.lru_cache(None)
def tema(nome):
    """graves domados (celular), corte acima de 6 kHz, nível constante"""
    x = ler(f'{RAIZ}/assets/trilha/{nome}.mp3'); g = corta(x, 160, o=2); x = corta(x-g*.62, 6000); x = corta(x, 35, 'high', 2)
    m = suave((corta(x, 120, 'high', 2)**2).mean(1), 6); m = np.roll(m, -3*SR); m[-3*SR:] = m[-3*SR-1]
    al = np.sqrt(np.maximum(m, (m.max()*.02)))
    if nome == 't4_final': return x/np.sqrt(m[:30*SR].max())      # mantém a subida do final
    return x/al[:, None]
def trilha(nome, n, desloc=0.):
    """n amostras contínuas do tema (laço com fusão de 3 s)"""
    x = tema(nome); i = int((INI[nome]+desloc)*SR); f = 3*SR
    if nome == 't4_final': y = np.zeros((n, 2)); soma(y, x[i:], 0); return y
    corpo = x[int(INI[nome]*SR):-8*SR]; r = np.linspace(0, 1, f)[:, None]; c = corpo[:-f].copy(); c[:f] = c[:f]*np.sqrt(r)+corpo[-f:]*np.sqrt(1-r)
    return np.tile(c, (n//len(c)+2, 1))[int(desloc*SR) % len(c):][:n]
# (cena, âncora): a trilha some 1 s antes e volta depois
SOME = [(1, 'They were destroyed'), (5, 'LSD.'), (7, 'Frank Olson went'), (8, 'The family realized'), (18, 'No one was'), (19, 'And maybe')]

def cena_som(n, dur):
    """(voz, efeitos) da cena"""
    import cenas_ep001 as E
    N = int(round(dur*SR)); v = np.zeros((N, 2)); fx = np.zeros((N, 2))
    if n == 3:
        x = sfx('vinheta_base_1'); soma(fx, borda(x*(db(-9)/np.abs(x).max()), 0, .3), 0)
        x = ler(RAIZ+'/assets/marca/voz/vinheta_voz_grave.mp3'); soma(v, borda(x*(db(-19)/rms(x)), .02, .1), 2.3); x = sfx('impacto_grave_2'); soma(fx, x*(db(-13)/np.abs(x).max()), 2.3)
    elif n == 20:
        for i in range(6): x = sfx('piano_nota_grave_1'); soma(fx, borda(x*(db(-20)/np.abs(x).max()), 0, .3), 6.2*i+.15)
    elif n < 20:
        soma(v, borda(voz_ok(narr(n)), .01, .03), 0); c = E.cena(n); fx = efeitos(escolhe(c.eventos, [p[0] for p in c.p], dur), N)
    return v, fx
def ducking(voz):
    """1 = voz presente (sobe rápido, solta em ~0,7 s)"""
    e = np.sqrt(suave((voz**2).mean(1), .05)); g = (e > db(-45)).astype(float); g = np.minimum(1, suave(g, .7)*2.6); return np.clip(np.roll(g, -int(.3*SR)), 0, 1)
SOB, ABERTA = -40, -31      # nível da trilha: com voz (20 dB abaixo dela) e nas aberturas
def cama(blocos, some, dados, v, folga=2.5):
    """blocos: [(t0, t1, tema)]; some: [t]; dados: [(t0, t1)]"""
    N = len(v); y = np.zeros((N, 2)); t = lambda s: int(s*SR); uso = {}
    for a, b, nome in blocos:
        a0, b0 = max(0, a-folga/2), min(N/SR, b+folga/2); x = trilha(nome, t(b0)-t(a0), uso.get(nome, 0)); uso[nome] = uso.get(nome, 0)+b-a
        soma(y, borda(x, folga if a > 0 else .6, folga if b < N/SR-.1 else 2.0), a0)
    niv = ABERTA+(SOB-ABERTA)*ducking(v); ext = np.zeros(N)
    for a, b in dados: ext[t(a):t(b)] = -3
    niv = niv+suave(ext, 1.5); g = 10**(niv/20)
    for s in some:
        i, j, k = t(max(0, s-1.35)), t(max(0, s-1.0)), t(s+.35); g[i:j] *= np.linspace(1, 0, j-i); g[j:k] = 0; f = min(N, k+t(1.4)); g[k:f] *= np.linspace(0, 1, t(1.4))[:f-k]
    return y*suave(g, .02)[:, None]
def junta(partes):
    v, fx = [np.concatenate([p[i] for p in partes]) for i in range(2)]; return v, fx
def grava(m, out, alvo=-14):
    """ganho fixo + limitador até o alvo: preserva a dinâmica"""
    b = m.astype(np.float32).tobytes(); e = ['-f','f32le','-ar',str(SR),'-ac','2','-i','-']
    r = subprocess.run(['ffmpeg','-hide_banner','-nostats',*e,'-af','alimiter=limit=0.7:level=0,ebur128','-f','null','-'], input=b, capture_output=True).stderr.decode(); g = alvo-float(r[r.rindex('Summary'):].split('I:')[1].split()[0])
    for _ in range(3):
        f = f'alimiter=limit=0.7:level=0,volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=0,aresample={SR}'
        subprocess.run(['ffmpeg','-y','-v','error',*e,'-af',f,'-c:a','pcm_s16le',out], input=b, check=True)
        r = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','ebur128=peak=true','-f','null','-'], capture_output=True).stderr.decode()
        t = r[r.rindex('Summary'):]; I = float(t.split('I:')[1].split()[0]); pk = float(t.split('Peak:')[1].split()[0])
        if abs(I-alvo) < .2: break
        g += alvo-I
    print(f'{os.path.basename(out)}: {I} LUFS, pico {pk} dBTP'); return I, pk
