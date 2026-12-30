"""PA001 F-82 Twin Mustang: short vertical 1080x1920. Visual próprio do Power Archive (grafite, verde apagado, off-white, vermelho).
uso: montar.py            renderiza tudo e mixa
     montar.py folha      só a folha de conferência (rápido)"""
import sys, os, json, subprocess, functools
AQ = os.path.dirname(os.path.abspath(__file__))+'/'; RAIZ = os.path.abspath(AQ+'../../..')
sys.path.insert(0, RAIZ+'/scripts')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (5, 3, 1))
GRAF, OFF, VERDE, VERM, LINHA = map(hx, ('#14181A', '#EDEAE0', '#8FA37A', '#D0402F', '#5E6E5A'))
PY, PH = 0, 1920             # a imagem ocupa a tela toda
TY, LY, SY = 366, 1415, 1512 # topo das etiquetas, altura da legenda, altura do crédito da foto
N = json.load(open(AQ+'narracao/palavras_g.json')); PAL = N['palavras']; VOZ = N['duracao']; FIM = 2.9; DUR = round((VOZ+.15+FIM)*FPS)/FPS
lin = lambda x: min(1., max(0., x)); ease = lambda x: lin(x)**2*(3-2*lin(x)); sai = lambda x: 1-(1-lin(x))**3
def em(frase, n=1):
    """instante em que começa a n-ésima ocorrência da frase"""
    f = frase.split(); c = 0
    for i in range(N['n_gancho'], len(PAL)):   # pula a frase da abertura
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
CORES = {'voo_coreia', 'esquadrao68', 'rasante', 'producao'}     # fotos coloridas de época: mantêm a cor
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
@functools.lru_cache(None)
def clipe_(arq):
    c = cv2.VideoCapture(AQ+'clipes/'+arq+'.mp4'); Q = []
    while True:
        ok, f = c.read()
        if not ok: break
        Q.append(f)
    g = np.concatenate([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[::8, ::8].ravel() for f in Q[::5]]); a, b = np.percentile(g, [1, 99.3]); L = np.clip((np.arange(256)-a)/(b-a), 0, 1)*228+8
    lut = np.clip(np.stack([L*.95+3, L+3, L*.97+2], -1), 0, 255).astype(np.uint8)[None]
    return [cv2.LUT(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), lut) for f in Q]
@functools.lru_cache(None)
def sombra():
    """escurece de leve atrás do cabeçalho e das legendas"""
    y = np.arange(H, dtype=np.float32); a = 1-.62*np.clip(1-(y-330)/220, 0, 1); b = 1-.42*np.clip((y-1180)/240, 0, 1); return (a*b)[:, None, None]
def moldura(q, p, n, fonte_txt):
    q[:] = np.clip(p.astype(np.float32)*vinh(W, H)*sombra()+grao(n//2 % 5), 0, 255).astype(np.uint8)
    if fonte_txt: esc(q, fonte_txt, W/2, SY, 25, OFF, 'mono', .85, 'c', .8)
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

# ---------- desenho técnico visto de cima (medidas aproximadas em pés, nariz para cima) ----------
def fus(x, L=39., w=3.1):
    """uma fuselagem: nariz em y=0, cauda em y=L"""
    y = np.array([0, .02, .06, .14, .3, .42, .6, .8, .95, 1])*L; k = np.array([.12, .42, .72, .92, 1, 1, .8, .48, .24, .1])*w/2
    return np.concatenate([np.stack([x+k, y], 1), np.stack([x-k[::-1], y[::-1]], 1)])
def cab(x, y0=13.5, y1=19.5, w=1.9): a = np.linspace(0, 2*np.pi, 40); return np.stack([x+np.sin(a)*w/2, (y0+y1)/2-np.cos(a)*(y1-y0)/2], 1)
def hel(x): return np.array([[x-5.6, -.5], [x+5.6, -.5], [x+5.6, -.25], [x-5.6, -.25]])
P51 = dict(asa=[np.array([[-18.5, 13.3], [-18.5, 17.2], [0, 19.6], [18.5, 17.2], [18.5, 13.3], [0, 10.2]])], cauda=[np.array([[-6.6, 28.6], [-6.6, 31.2], [0, 32], [6.6, 31.2], [6.6, 28.6], [0, 27.4]])], fus=[fus(0, 32.)], cab=[cab(0, 12.5, 18)], hel=[hel(0)])
D2 = 7.2
F82 = dict(asa=[np.array([[-25.6, 14], [-25.6, 18], [-D2, 20.4], [D2, 20.4], [25.6, 18], [25.6, 14], [D2, 10.8], [-D2, 10.8]])], cauda=[np.array([[-D2, 34.6], [D2, 34.6], [D2, 37.8], [-D2, 37.8]])],
           fus=[fus(-D2), fus(D2)], cab=[cab(-D2), cab(D2)], hel=[hel(-D2), hel(D2)])
def aviao(q, A, x, y, e, op=1., ang=0., acesos=(), cor=OFF, cheio=.16, giro=0.):
    """e = pixels por pé; (x, y) = centro do avião; acesos = {parte: força}"""
    if op <= .01: return
    c, s = np.cos(ang), np.sin(ang); ac = dict(acesos); m = np.array([0, 18.]); cam = q.copy()
    def pt(a): a = (a-m)*e; return np.round(np.stack([x+a[:, 0]*c-a[:, 1]*s, y+a[:, 0]*s+a[:, 1]*c], 1)*16).astype(np.int32)[None]
    for parte in ('asa', 'cauda', 'fus', 'cab', 'hel'):
        f = ac.get(parte, 0)
        for i, a in enumerate(A[parte]):
            g = max(f, ac.get(f'{parte}{i}', 0)); b = np.float32(GRAF)*(1-cheio)+np.float32(cor)*cheio*(1.6 if parte in('fus',) else 1); b = b*(1-g)+np.float32(VERM)*g
            if parte == 'cab' and i and 'cab0' in ac and g: b = np.float32(GRAF)*(1-g)+np.float32(VERDE)*g
            if parte == 'hel': a = a.copy(); mx = a[:, 0].mean(); a[:, 0] = mx+(a[:, 0]-mx)*(.55+.45*abs(np.cos(giro)))
            cv2.fillPoly(cam, pt(a), tuple(map(float, b)), cv2.LINE_AA, 4); cv2.polylines(cam, pt(a), True, cor, 3 if e > 9 else 2, cv2.LINE_AA, 4)
    cv2.addWeighted(cam, op, q, 1-op, 0, q)
def cotas(q, x, y, e, op, meia, txt):
    X0, X1 = int(x-meia*e), int(x+meia*e); c = tuple(int(v*op+g*(1-op)) for v, g in zip(LINHA, GRAF)); cv2.line(q, (X0, y), (X1, y), c, 2, cv2.LINE_AA)
    for X in (X0, X1): cv2.line(q, (X, y-14), (X, y+14), c, 2, cv2.LINE_AA)
CY = 860
def partes(tf, te, tc, tu):
    """dois corpos, dois motores, duas cabines, um avião"""
    def d(q, t, D, n):
        q[:] = fundo('nasa_1948', .45); ac = {}
        for nome, a, b in (('fus', tf, te), ('hel', te, tc), ('cab', tc, tu)): ac[nome] = ease((t-a)/.12)*(1-ease((t-b)/.12))
        u = ease((t-tu)/.15); e = 19.2*(1+.05*t/D)*(1+.05*np.exp(-max(0, t-tu)*9)*(t >= tu)); aviao(q, F82, W/2, CY+80, e, sai(t/.25), acesos=ac, giro=t*40, cor=OFF)
        it = [(tf, '2', 'FUSELAGES'), (te, '2', 'ENGINES'), (tc, '2', 'COCKPITS'), (tu, '1', 'AIRPLANE')]; i = max([k for k, z in enumerate(it) if t >= z[0]] or [0]); t0, num, r = it[i]; k = sai((t-t0)/.18)
        if t >= t0: a = tx(num, 170).shape[1]; b = tx(r, 92).shape[1]; X = W/2-(a+b)/2; esc(q, num, X+10, 450, 170, VERM if i == 3 else VERDE, op=k, al='e', esca=1); esc(q, r, X+a+6, 462, 92, op=k, al='e')
    d.classe = 'graf'; return d
def junta(tn, tp):
    """dois P-51 se encostam; carimbo de NÃO; vira o F-82"""
    def d(q, t, D, n):
        q[:] = fundo('nasa_helices', .5); k = ease((t-.35)/1.9); e = 17.5; m = ease((t-tp)/.35); x = 330-(330-D2*e)*k
        tr = 9*np.exp(-max(0, t-tn)*9)*np.sin(t*90)*(t > tn)
        if m < 1:
            for s in (-1, 1): aviao(q, P51, W/2+s*x+tr, CY+80, e, sai(t/.3)*(1-m), giro=t*40+s, cor=OFF)
            if t < tn: esc(q, 'P-51  +  P-51  ?', W/2, 455, 92, op=sai(t/.3)*(1-m))
        if t >= tn and m < 1:
            j = 1-(1-lin((t-tn)/.14))**2; a = tx('NOT TWO P-51s', 112, 'mono'); a = cv2.copyMakeBorder(a, 14, 14, 24, 24, cv2.BORDER_CONSTANT); cv2.rectangle(a, (5, 5), (a.shape[1]-6, a.shape[0]-6), 255, 9); h, w = a.shape
            FD = np.full_like(a, 255); R_ = lambda b: cv2.warpAffine(b, cv2.getRotationMatrix2D((w/2, h/2), 6, 1)+np.float32([[0, 0, 40], [0, 0, 70]]), (w+80, h+140))
            L = cv2.warpAffine(a, cv2.getRotationMatrix2D((w/2, h/2), 6, 1)+np.float32([[0, 0, 40], [0, 0, 70]]), (w+80, h+140)); z = 1+.7*(1-j); L = cv2.resize(L, None, fx=z, fy=z); G_ = cv2.resize(R_(FD), None, fx=z, fy=z); mist(q, G_, W/2-L.shape[1]/2, CY+60-L.shape[0]/2, GRAF, .8*j*(1-m)); mist(q, L, W/2-L.shape[1]/2, CY+60-L.shape[0]/2, VERM, j*(1-m))
        if m > 0: aviao(q, F82, W/2, CY+80, 19.2*(1+.03*(t-tp)), m, giro=t*40, cor=OFF); esc(q, 'A NEW DESIGN', W/2, 455, 104, VERDE, op=m)
    d.classe = 'graf'; return d
def pilotos(t1, t2):
    def d(q, t, D, n):
        q[:] = fundo('esquadrao68', .4); a = ease((t-t1)/.12)*(1-ease((t-t2)/.12)); b = ease((t-t2)/.12); e = 19.2*(1+.05*t/D); aviao(q, F82, W/2, CY+55, e, sai(t/.2), acesos=dict(cab0=a, cab1=b), giro=t*40)
        for s, on, r, c in ((-1, ease((t-t1)/.12), 'FLIES', VERM), (1, b, 'RESTS', VERDE)):
            X = W/2+s*255; k = sai((t-(t1 if s < 0 else t2))/.18)
            if on > 0: cx(q, X-235, 395, X+235, 545, c, .92*k); esc(q, 'ONE '+r, X, 472, 72, GRAF if s > 0 else OFF, op=k); cv2.line(q, (int(X), 545), (int(W/2+s*D2*e), int(CY+55-4*e)), c, 4, cv2.LINE_AA)
    d.classe = 'graf'; return d

# ---------- mapa do voo ----------
import motor as M
HAV, NY = (-157.94, 21.33), (-73.87, 40.78)
def circulo(a, b, n=160):
    f = lambda p: np.array([np.cos(np.radians(p[1]))*np.cos(np.radians(p[0])), np.cos(np.radians(p[1]))*np.sin(np.radians(p[0])), np.sin(np.radians(p[1]))]); u, v = f(a), f(b); w = np.arccos(u@v); s = np.linspace(0, 1, n)[:, None]
    p = (np.sin((1-s)*w)*u+np.sin(s*w)*v)/np.sin(w); return np.stack([np.degrees(np.arctan2(p[:, 1], p[:, 0])), np.degrees(np.arcsin(p[:, 2]))], 1)
def voo(tv, tn, tm, th):
    """rota Havaí a Nova York: começa em tv; NONSTOP em tn; milhas em tm; horas em th"""
    R = circulo(HAV, NY); R = np.stack([R[:, 0], M.merc(R[:, 1])], 1); P = [np.stack([a[:, 0], M.merc(a[:, 1])], 1) for pr, a, lo, hi in M.geo('ne_110m_admin_0_countries') if lo[0] < -20 and hi[1] > -20]; T1 = th+.75
    def d(q, t, D, n):
        k = ease((t-tv)/(T1-tv)); c = R[int(k*159)]; f = ease(t/.9); la = (70+20*ease((t-tv)/2.4))*1.0; z = ease((t-T1+1.2)/1.2); mx = (c[0]+14)*(1-ease((t-tv)/1.8))+(c[0]*.45-116*.55)*ease((t-tv)/1.8); my = c[1]*.5+M.merc(33)*.5; e = W/la
        q[:] = grade(); X = lambda a: np.stack([(a[:, 0]-mx)*e+W/2, CY-60-(a[:, 1]-my)*e], 1); I = lambda a: np.round(X(a)*16).astype(np.int32)[None]
        for a in P:
            v = X(a)
            if v[:, 0].max() < 0 or v[:, 0].min() > W: continue
            cv2.fillPoly(q, I(a), tuple(int(g+15) for g in GRAF), cv2.LINE_AA, 4); cv2.polylines(q, I(a), True, LINHA, 2, cv2.LINE_AA, 4)
        i = max(1, int(k*159)); cv2.polylines(q, I(R), False, tuple(int(v*.7) for v in LINHA), 2, cv2.LINE_AA, 4)
        if k > 0: cv2.polylines(q, I(R[:i+1]), False, VERM, 7, cv2.LINE_AA, 4)
        for p, r, dy, vis in ((R[:1], 'HAWAII', 130, sai(t/.3)), (R[-1:], 'NEW YORK', 165, sai((t-tv-.7)/.3))):
            x, y = X(p)[0]
            if -50 < x < W+50 and y+dy < 1125: cv2.circle(q, (int(x), int(y)), 12, OFF, -1, cv2.LINE_AA); w = tx(r, 44).shape[1]; esc(q, r, np.clip(x, w/2+20, W-w/2-20), y+dy, 44, op=vis, sombra=.8)
        v = X(R)[[max(0, i-3), min(159, i+3)]]; x, y = X(R[i:i+1])[0]; an = np.arctan2(v[1, 1]-v[0, 1], v[1, 0]-v[0, 0])+np.pi/2; aviao(q, F82, x, y, 6.2, 1, an, cor=OFF, cheio=.75)
        q[:] = (q*sombra()).astype(np.uint8)
        tarja(q, 'SIMULATION', 28, TY+42, 30); esc(q, 'APPROX. ROUTE', W-28, TY+42, 26, OFF, 'mono', .75, 'd')
        hh = 14.55*k; cx(q, 54, 1150, W-54, 1330, GRAF, .86); cx(q, 54, 1150, W-54, 1155, VERM)
        kh = 1+.12*np.exp(-max(0, t-th)*6)*(t > th); km = 1+.12*np.exp(-max(0, t-tm)*6)*(t > tm)
        esc(q, f'{int(hh):02d}:{int(hh*60)%60:02d}' if k < 1 else '~14.5 HRS', 290, 1222, 80, OFF, 'mono', esca=kh); esc(q, 'FLIGHT TIME', 290, 1296, 28, VERDE, 'mono')
        esc(q, f'{int(5000*k/10)*10:,} MI' if k < 1 else '~5,000 MI', 790, 1222, 80, OFF, 'mono', esca=km); esc(q, 'DISTANCE', 790, 1296, 28, VERDE, 'mono')
        if t >= tn: j = sai((t-tn)/.15); o = 1-ease((t-tn-1.6)/.25); cx(q, W/2-290*j, TY+190, W/2+290*j, TY+320, VERM, .93*o); esc(q, 'NONSTOP', W/2, TY+252, 104, op=j*o)
    d.classe = 'graf'; return d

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
exec(open(AQ+'planos.py').read())
PL = planos(); INI = [p[0] for p in PL]
def legendas():
    bl, at = [], []
    for i, w in enumerate(PAL):
        at.append(w); s = ' '.join(x[0] for x in at); prox = PAL[i+1] if i+1 < len(PAL) else None
        if prox is None or len(at) >= 4 or len(s)+len(prox[0]) > 19 or s[-1] in '.,?!' or prox[1]-w[2] > .6: bl.append([at[0][1], w[2]+.1, at]); at = []
    for a, b in zip(bl, bl[1:]): a[1] = b[0] if b[0]-a[1] < .3 else a[1]
    return bl
LG = legendas()
def quadro(n):
    t = n/FPS; q = np.empty((H, W, 3), np.uint8); i = max(k for k, a in enumerate(INI) if a <= t+1e-6); t1 = INI[i+1] if i+1 < len(PL) else DUR; PL[i][1](q, t-INI[i], t1-INI[i], n)
    if t < VOZ+.15:
        esc(q, 'THE MACHINE FILES', 54, 300, 34, OFF, 'mono', .95, 'e'); esc(q, 'NO. 001', W-54, 300, 34, VERDE, 'mono', .95, 'd'); cx(q, 54, 334, 54+(W-108)*t/VOZ, 338, VERM); cx(q, 54+(W-108)*t/VOZ, 334, W-54, 338, LINHA, .6)
        for a, b, ws in [x for x in LG if x[0]-.02 <= t < x[1]][-1:]:
            if True:
                tam = 96; L = [tx(w[0], tam).shape[1]-20 for w in ws]; sp = 24
                while sum(L)+sp*(len(L)-1) > W-100: tam -= 4; L = [tx(w[0], tam).shape[1]-20 for w in ws]
                X = W/2-(sum(L)+sp*(len(L)-1))/2; k = .94+.06*sai((t-a)/.1)
                for w, l in zip(ws, L): ag = w[1]-.03 <= t; esc(q, w[0], X, LY, tam, OFF if ag else tuple(int(v*.8) for v in (175, 205, 190)), op=1., al='e', sombra=.9, esca=1); X += l+sp
    return q
def som():
    import som_ep001 as S
    n = int(DUR*S.SR); v = np.zeros((n, 2)); S.soma(v, S.voz_ok(S.ler(AQ+'narracao/narracao_g.wav')), 0); import suave; fx = suave.efeitos(S, EVENTOS, n)
    mx = v+fx+S.cama([(0, N['pre'], 't1_tensao'), (N['pre'], em('Then came'), 't2_investigacao'), (em('Then came'), DUR, 't1_tensao')], [], [], v)*1.25
    from aeronaves import aeronaves; mx = mx+suave.avioes(S, aeronaves(S, v, em, N['pre'], AQ+'sons/')); print(S.grava(mx, AQ+'render/som.wav'))
def parte(a):
    k, i, j = a; from render import ffw
    p = ffw(f'{AQ}render/v{k}.mp4', W, H, 22)
    for n in range(i, j): p.stdin.write(quadro(n).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    os.makedirs(AQ+'render', exist_ok=True); NQ = round(DUR*FPS); print(f'{DUR:.2f}s {len(PL)} planos')
    from multiprocessing import Pool
    if sys.argv[1:] == ['folha']:
        ns = [round((a+(b-a)*f)*FPS) for a, b in zip(INI, INI[1:]+[DUR]) for f in ((.25, .85) if b-a > 1.2 else (.6,))]
        with Pool(4) as p: F = p.map(quadro, [min(NQ-1, n) for n in ns], chunksize=2)
        F = [cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA) for f in F]
        while len(F) % 10: F.append(F[0]*0)
        cv2.imwrite(AQ+'render/folha.jpg', np.vstack([np.hstack(F[i:i+10]) for i in range(0, len(F), 10)])); sys.exit()
    c = np.linspace(0, NQ, 9).astype(int)
    with Pool(4, maxtasksperchild=1) as p: p.map(parte, [(k, c[k], c[k+1]) for k in range(8)], chunksize=1)
    open(AQ+'render/lista.txt', 'w').write(''.join(f"file 'v{k}.mp4'\n" for k in range(8))); som(); os.makedirs(AQ+'saida', exist_ok=True)
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',AQ+'render/lista.txt','-i',AQ+'render/som.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',AQ+'saida/pa001_f82_v3.mp4'], check=True); print('pronto')
