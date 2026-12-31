"""PA002 Royce Williams: short vertical 1080x1920. Visual próprio do Power Archive (grafite, verde apagado, off-white, vermelho).
uso: montar.py            renderiza tudo e mixa
     montar.py folha      só a folha de conferência (rápido)"""
import sys, os, json, subprocess, functools
AQ = os.path.dirname(os.path.abspath(__file__))+'/'; RAIZ = os.path.abspath(AQ+'../../..')
sys.path[:0] = [RAIZ+'/scripts', AQ, AQ+'../pa001_f82']
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (5, 3, 1))
GRAF, OFF, VERDE, VERM, LINHA = map(hx, ('#14181A', '#EDEAE0', '#8FA37A', '#D0402F', '#5E6E5A'))
PY, PH = 0, 1920             # a imagem ocupa a tela toda
TY, LY, SY = 366, 1290, 285 # topo das etiquetas, altura da legenda, altura do crédito da foto
N = json.load(open(AQ+'narracao/palavras.json')); PAL = N['palavras']; VOZ = N['duracao']; FIM = .05; DUR = round((VOZ+.15+FIM)*FPS)/FPS
lin = lambda x: min(1., max(0., x)); ease = lambda x: lin(x)**2*(3-2*lin(x)); sai = lambda x: 1-(1-lin(x))**3
def em(frase, n=1):
    """instante em que começa a n-ésima ocorrência da frase"""
    f = frase.split(); c = 0
    for i in range(len(PAL)):   # pula a frase da abertura
        if [p[0].strip('.,?!') for p in PAL[i:i+len(f)]] == f:
            c += 1
            if c == n: return PAL[i][1]
    raise KeyError(frase)
@functools.lru_cache(None)
def fonte(nome, tam):
    d = RAIZ+'/assets/marca/fontes/'
    if nome == 'mono': return ImageFont.truetype(d+'IBMPlexMono-Bold.ttf', tam)
    f = ImageFont.truetype(d+'Inter.ttf', tam); f.set_variation_by_axes([32, 850 if nome == 'b' else 600]); return f
@functools.lru_cache(400)
def tx(txt, tam, fnt='b'):
    f = fonte(fnt, tam); w = int(f.getlength(txt))+20; im = Image.new('L', (w, int(tam*1.4)), 0); ImageDraw.Draw(im).text((10, tam*.1), txt, font=f, fill=255); return np.asarray(im)
def mist(q, a, x, y, cor, op=1.):
    h, w = a.shape; x, y = int(round(x)), int(round(y)); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(q.shape[1], x+w), min(q.shape[0], y+h)
    if X1 <= X0 or Y1 <= Y0 or op <= 0: return
    k = a[Y0-y:Y1-y, X0-x:X1-x, None].astype(np.float32)*(op/255); r = q[Y0:Y1, X0:X1]; r[:] = (r*(1-k)+np.float32(cor)*k).astype(np.uint8)
def esc(q, txt, x, y, tam, cor=OFF, fnt='b', op=1., al='c', sombra=0, esca=1.):
    """texto; (x, y) = centro (al c), ou borda esquerda/direita na altura do centro"""
    a = tx(txt, tam, fnt)
    if esca != 1: a = cv2.resize(a, None, fx=esca, fy=esca, interpolation=cv2.INTER_LINEAR)
    X = x-a.shape[1]/2 if al == 'c' else x-10 if al == 'e' else x-a.shape[1]+10; Y = y-a.shape[0]/2
    if sombra: b = cv2.GaussianBlur(cv2.dilate(cv2.copyMakeBorder(a, 16, 16, 16, 16, cv2.BORDER_CONSTANT), np.ones((9, 9), np.uint8)), (0, 0), 5); mist(q, b, X-16, Y-16, (0, 0, 0), sombra*op)
    mist(q, a, X, Y, cor, op); return a.shape[1]
def cx(q, x0, y0, x1, y1, cor, op=1.):
    x0, y0, x1, y1 = [int(v) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
    if x1 > x0 and y1 > y0: r = q[y0:y1, x0:x1]; r[:] = cv2.addWeighted(r, 1-op, np.full_like(r, cor), op, 0)
def tarja(q, txt, x, y, tam=34, cor=GRAF, letra=OFF, op=1., al='e', fio=VERM):
    w = tx(txt, tam, 'mono').shape[1]; X = x if al == 'e' else x-w/2-14; cx(q, X, y-tam*.85, X+w+22, y+tam*.85, cor, .82*op); cx(q, X, y-tam*.85, X+7, y+tam*.85, fio, op); esc(q, txt, X+16, y, tam, letra, 'mono', op, 'e')
@functools.lru_cache(None)
def grade():
    y, x = np.mgrid[:H, :W].astype(np.float32); q = np.empty((H, W, 3), np.float32); q[:] = GRAF
    q += (18*np.exp(-(((x/W-.5)/.7)**2+((y/H-.42)/.4)**2)))[..., None]*np.float32((.85, 1.05, .9))
    for g in range(0, H, 60): q[g] += 7
    for g in range(0, W, 60): q[:, g] += 7
    return np.clip(q, 0, 255).astype(np.uint8)
@functools.lru_cache(None)
def grao(k): r = np.random.default_rng(k).normal(0, 5, (PH//2, W//2)).astype(np.float32); return cv2.resize(r, (W, PH))[..., None]
@functools.lru_cache(None)
def vinh(w, h):
    y, x = np.mgrid[:h, :w].astype(np.float32); d = np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2); return np.clip(1.04-.42*np.clip(d-.5, 0, None), .4, 1.04)[..., None]
def tom(im, auto=True):
    """preto e branco levemente esverdeado, contraste automático"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    if auto: a, b = np.percentile(g, [1, 99]); g = np.clip((g-a)/(b-a+1e-3), 0, 1)*232+8
    return np.clip(np.stack([g*.95+3, g*1.0+3, g*.97+2], -1), 0, 255).astype(np.uint8)
CORES = set(); CORCL = {'conves', 'estrela', 'pouso', 'pouso2', 'equipe', 'navio', 'w1_seis', 'w2_ordem'}     # filmes coloridos: mantêm a cor
def cor(im):
    f = im.astype(np.float32); g = f.mean(-1, keepdims=True); a, b = np.percentile(g, [.5, 99.5]); f = g+(f-g)*.88
    return np.clip(np.clip((f-a)/(b-a), 0, 1)**1.04*238+6, 0, 255).astype(np.uint8)
@functools.lru_cache(None)
def foto_(arq):
    im = cv2.imread(AQ+'fotos/'+arq+'.jpg'); assert im is not None, arq
    k = 2400/im.shape[1]
    if k < 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    p = cv2.imread(AQ+'fotos/profundidade/'+arq+'.png', 0); p = cv2.resize(p, (im.shape[1]//4, im.shape[0]//4)).astype(np.float32)/255-.5 if p is not None else None
    return (cor if arq in CORES else tom)(im), p
def filmecor(f):
    """tira parte do azul do filme velho e recupera contraste"""
    f = f.astype(np.float32); m = f.mean((0, 1)); k = np.clip(m.mean()/m, .72, 1.45)**.6; f = f*k; g = f.mean(-1, keepdims=True); f = g+(f-g)*1.05; return np.clip((f-14)*1.09, 0, 255).astype(np.uint8)
class Filme:
    """quadros já tratados, lidos do disco um a um (pouca memória)"""
    def __init__(s, arq): s.d = f'{AQ}render/filme/{arq}/'; s.n = len(os.listdir(s.d))
    def __len__(s): return s.n
    def __getitem__(s, i): return cv2.imread(f'{s.d}{i:04d}.jpg')
@functools.lru_cache(None)
def clipe_(arq): return Filme(arq)
def prepara_filme(arq):
    c = cv2.VideoCapture(AQ+'clipes/'+arq+'.mp4'); d = f'{AQ}render/filme/{arq}/'; os.makedirs(d, exist_ok=True); lut = None; i = 0
    if not arq.startswith('w') and arq not in CORCL:
        g = []; k = 0
        while True:
            ok, f = c.read()
            if not ok: break
            if k % 10 == 0: g.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[::8, ::8].ravel())
            k += 1
        lo, hi = np.percentile(np.concatenate(g), [1, 99.3]); L = np.clip((np.arange(256)-lo)/(hi-lo), 0, 1)**(2.6 if arq == 'tracos' else 1.7 if arq == 'vultos' else 1.)*228+8; lut = np.clip(np.stack([L*.95+3, L+3, L*.97+2], -1), 0, 255).astype(np.uint8)[None]; c.release(); c = cv2.VideoCapture(AQ+'clipes/'+arq+'.mp4')
    while True:
        ok, f = c.read()
        if not ok: break
        if lut is not None: f = cv2.LUT(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), lut)
        elif arq in CORCL and not arq.startswith('w'): f = filmecor(f)
        cv2.imwrite(f'{d}{i:04d}.jpg', f, [1, 94]); i += 1
@functools.lru_cache(None)
def sombra():
    """escurece de leve atrás do cabeçalho e das legendas"""
    y = np.arange(H, dtype=np.float32); a = 1-.22*np.clip(1-(y-330)/220, 0, 1); b = 1-.42*np.clip((y-1180)/240, 0, 1); return (a*b)[:, None, None]
def moldura(q, p, n, fonte_txt):
    q[:] = np.clip(p.astype(np.float32)*vinh(W, H)*sombra()+grao(n//2 % 5), 0, 255).astype(np.uint8)
    if fonte_txt: esc(q, fonte_txt, W/2, SY, 34, OFF, 'mono', .92, 'c', .95)
def completa(p, Y, h):
    """onde a imagem não alcança, o próprio céu/chão continua, desfocado aos poucos"""
    if Y <= 0 and Y+h >= H: return p
    y = np.arange(H, dtype=np.float32); k = np.clip((np.maximum(Y-y, y-(Y+h))+50)/170, 0, 1); k = (k*k*(3-2*k))[:, None, None]
    b = cv2.resize(cv2.GaussianBlur(cv2.resize(p, (W//12, H//12), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H), interpolation=cv2.INTER_CUBIC); return (p*(1-k)+b*k).astype(np.uint8)
def onde(w, h, e, fx, fy, cy): X = float(np.clip(W/2-fx*w*e, W-w*e, 0)); Y = float(np.clip(cy-fy*h*e, H-h*e, 0)) if h*e >= H else cy-h*e/2; return X, Y
def foto(arq, fnt, z0=1.0, z1=1.1, f0=(.5, .5), f1=None, par=1., alt=1920, cy=830):
    """alt = altura da imagem na tela; f0 → f1 = ponto da foto no centro (movimento)"""
    f1 = f1 or f0
    def d(q, t, D, n):
        im, dp = foto_(arq); h, w = im.shape[:2]; k = t/D; k = k+.12*np.sin(np.pi*k)*(1-k); e = max(W/w, alt/h)*(z0+(z1-z0)*k); X, Y = onde(w, h, e, f0[0]+(f1[0]-f0[0])*k, f0[1]+(f1[1]-f0[1])*k, cy)
        gx, gy = np.meshgrid(np.linspace(0, W-1, W//4, dtype=np.float32), np.linspace(0, H-1, H//4, dtype=np.float32)); mx, my = np.float32((gx-X)/e), np.float32((gy-Y)/e)
        if dp is not None and par: P = cv2.remap(dp, mx/4, my/4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); mx = mx+P*(k-.5)*W*.035*par/e
        p = cv2.remap(im, cv2.resize(np.float32(mx), (W, H)), cv2.resize(np.float32(my), (W, H)), cv2.INTER_CUBIC if e > .9 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101); moldura(q, completa(p, Y, h*e), n, fnt)
    d.classe = 'foto'; return d
def filme(arq, fnt, ini=0., vel=1., z=1.0, z1=1.05, fx=.5, fy=.5, fx1=None, alt=1920, cy=830):
    def d(q, t, D, n):
        Q = clipe_(arq); v = min(vel, (len(Q)/30-ini-.05)/D); i = min(len(Q)-1, int((ini+t*v)*30)); im = Q[i]; h, w = im.shape[:2]; e = max(W/w, alt/h)*(z+(z1-z)*t/D); X, Y = onde(w, h, e, fx+((fx if fx1 is None else fx1)-fx)*t/D, fy, cy)
        p = cv2.warpAffine(im, np.float32([[e, 0, X], [0, e, Y]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); moldura(q, completa(p, Y, h*e), n, fnt)
    d.classe = 'video'; return d
@functools.lru_cache(None)
def fundo(arq, fx=.5):
    """foto bem escura e desfocada atrás dos desenhos"""
    im, _ = foto_(arq); h, w = im.shape[:2]; e = 2050/h; X = int(np.clip(fx*w*e-W/2, 0, w*e-W)); p = cv2.resize(im, None, fx=e, fy=e)[65:65+H, X:X+W]; p = cv2.GaussianBlur(p, (0, 0), 7).astype(np.float32)
    return np.clip(grade()*.8+p*np.float32((.1, .115, .1)), 0, 255).astype(np.uint8)

def rotulo(pl, *it):
    """tarjas sobre o painel: (texto, t, y relativo ao painel, tamanho)"""
    def d(q, t, D, n):
        pl(q, t, D, n)
        for x in it:
            r, t0, y, tam = x[:4]; k = sai((t-t0)/.2)
            if t >= t0: w = tx(r, tam, 'mono').shape[1]; tarja(q, r, 28-(1-k)*60, TY+y, tam, op=k)
    d.classe = pl.classe; return d
def batida(pl, t0):
    """tranco de câmera no instante t0"""
    def d(q, t, D, n):
        pl(q, t, D, n); a = t-t0
        if 0 <= a < .35: s = np.exp(-a*11); z = 1+.05*s; dx, dy = 14*s*np.sin(a*80), 11*s*np.cos(a*67); q[:] = cv2.warpAffine(q, np.float32([[z, 0, W/2*(1-z)+dx], [0, z, CY*(1-z)+dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    d.classe = pl.classe; return d
CY = 860
exec(open(AQ+'../pa001_f82/energia.py').read()); exec(open(AQ+'planos.py').read())
PL = planos(); INI = [p[0] for p in PL]
def legendas():
    bl, at = [], []
    for i, w in enumerate(PAL):
        at.append(w); s = ' '.join(x[0] for x in at); prox = PAL[i+1] if i+1 < len(PAL) else None
        if prox is None or len(at) >= 3 or len(s)+len(prox[0]) > 14 or s[-1] in '.,?!' or prox[1]-w[2] > .6: bl.append([at[0][1], w[2]+.1, at]); at = []
    for a, b in zip(bl, bl[1:]): a[1] = b[0] if b[0]-a[1] < .3 else a[1]
    return bl
LG = legendas()
def quadro(n):
    t = n/FPS; q = np.empty((H, W, 3), np.uint8); i = max(k for k, a in enumerate(INI) if a <= t+1e-6); t1 = INI[i+1] if i+1 < len(PL) else DUR; PL[i][1](q, t-INI[i], t1-INI[i], n)
    if t < VOZ+.08 and not any(a <= t < b for a, b in MUDO):
        for a, b, ws in [x for x in LG if x[0]-.02 <= t < x[1]][-1:]:
            tam = 138; T_ = [w[0].upper().rstrip('.,') for w in ws]; sp = 46
            while sum(tx(x, tam).shape[1]-20 for x in T_)+sp*(len(T_)-1) > W-110: tam -= 4
            L = [tx(x, tam).shape[1]-20 for x in T_]; X = W/2-(sum(L)+sp*(len(L)-1))/2; at = max([k for k, w in enumerate(ws) if w[1]-.03 <= t] or [0]); y = LY-34*np.exp(-max(0, t-a)*22)
            for k, (x, l) in enumerate(zip(T_, L)):
                g = k == at; esc(q, x, X+l/2, y, tam, AMAR if g else OFF, sombra=.95, esca=1+.16*np.exp(-max(0, t-ws[k][1]+.03)*16)*g)
                X += l+sp
    return q
def som():
    import som_ep001 as S
    n0 = int(DUR*S.SR); n = n0+3*S.SR; v = np.zeros((n, 2)); S.soma(v, S.voz_ok(S.ler(AQ+'narracao/narracao.wav')), 0); import suave; fx = suave.efeitos(S, EVENTOS, n)
    d1, d2 = N['depoimento']['d1'], N['depoimento']['d2']; a = em('An admiral'); e = d2[1]+.2
    porta = np.ones(n); [porta.__setitem__(slice(int(x*S.SR), int(y*S.SR)), .06) for x, y in ((d1[0]-.1, d1[1]), (d2[0]-.7, e))]; porta = S.suave(porta, .35)      # a trilha some quando ele fala
    mx = v+fx+S.cama([(0, em('Much of'), 't1_tensao'), (em('Much of'), em('Seven'), 't2_investigacao'), (em('Seven'), a, 't1_tensao'), (a, em('In 2026'), 't2_investigacao'), (em('In 2026'), n/S.SR, 't1_tensao')], [], [], v)*1.25*porta[:, None]
    from sons import avioes; mx = mx+suave.avioes(S, avioes(S, v, em, N, AQ)); k = int(1.0*S.SR); cauda = mx[n0:n0+k]*np.linspace(1, 0, k)[:, None]; mx = mx[:n0].copy(); mx[:k] += cauda      # o som do fim continua no começo
    print(S.grava(mx, AQ+'render/som.wav'))
def parte(a):
    k, i, j = a; from render import ffw
    p = ffw(f'{AQ}render/v{k}.mp4', W, H, 22)
    for n in range(i, j): p.stdin.write(quadro(n).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    os.makedirs(AQ+'render', exist_ok=True); NQ = round(DUR*FPS); print(f'{DUR:.2f}s {len(PL)} planos')
    from multiprocessing import Pool
    if sys.argv[1:] == ['filmes']:
        with Pool(4) as p: p.map(prepara_filme, sorted({f[:-4] for f in os.listdir(AQ+'clipes')}), chunksize=1)
        sys.exit()
    if sys.argv[1:] == ['folha']:
        ns = [round((a+(b-a)*f)*FPS) for a, b in zip(INI, INI[1:]+[DUR]) for f in ((.25, .85) if b-a > 1.2 else (.6,))]
        with Pool(4) as p: F = p.map(quadro, [min(NQ-1, n) for n in ns], chunksize=2)
        F = [cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA) for f in F]
        while len(F) % 10: F.append(F[0]*0)
        cv2.imwrite(AQ+'render/folha.jpg', np.vstack([np.hstack(F[i:i+10]) for i in range(0, len(F), 10)])); sys.exit()
    so = [int(x) for x in sys.argv[2:]] or range(8)      # junta 6 7 = refaz só essas partes
    if sys.argv[1:] != ['junta']:
      c = np.linspace(0, NQ, 9).astype(int)
      with Pool(4, maxtasksperchild=1) as p: p.map(parte, [(k, c[k], c[k+1]) for k in so], chunksize=1)
    open(AQ+'render/lista.txt', 'w').write(''.join(f"file 'v{k}.mp4'\n" for k in range(8))); som(); os.makedirs(AQ+'saida', exist_ok=True)
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',AQ+'render/lista.txt','-i',AQ+'render/som.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',AQ+'saida/pa002_royce_v1.mp4'], check=True); print('pronto')
