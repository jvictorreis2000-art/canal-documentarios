"""Motor visual do canal. Cada plano é uma função do tempo: plano(t, dur) -> quadro BGR uint8.
Funciona em 1920x1080 (longo) e 1080x1920 (Shorts): chame config(w, h) antes de criar os planos."""
import os, json, random, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CHANNEL_NAME = "Has Anyone Told You This?"
HANDLE = "@HasAnyoneToldYouThis"
FPS = 30
hexbgr = lambda s: tuple(int(s[i:i+2], 16) for i in (5, 3, 1))
PRETO, PAPEL, BRANCO, AMBAR, VERM = map(hexbgr, ('#0B0B0C', '#D9D3C7', '#F2F0EB', '#C8962E', '#8E2B23'))
W, H, V, S = 1920, 1080, False, 1.0

def config(w, h):
    global W, H, V, S
    W, H, V = w, h, h > w
    S = 0.84 if V else 1.0
    for f in (_vinh, _graos, fundo_base, fonte): f.cache_clear()

@functools.lru_cache(None)
def fonte(nome, tam):
    d = RAIZ + '/assets/marca/fontes/'
    if nome == 'serif': return ImageFont.truetype(d + 'LibreBaskerville.ttf', tam)
    if nome == 'mono': return ImageFont.truetype(d + 'IBMPlexMono-Regular.ttf', tam)
    if nome == 'monob': return ImageFont.truetype(d + 'IBMPlexMono-Bold.ttf', tam)
    f = ImageFont.truetype(d + 'Inter.ttf', tam)
    if nome == 'interb': f.set_variation_by_axes([32, 800])
    return f

def ease(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def lin(x): return min(1., max(0., x))
def fade(t, ini, d=.4, fim=None, df=.4):
    a = ease((t-ini)/d)
    return a if fim is None else a*(1-ease((t-fim)/df))

# ---------- acabamento comum ----------
@functools.lru_cache(None)
def _vinh():
    y, x = np.mgrid[:H, :W].astype(np.float32)
    d = np.sqrt(((x-W/2)/(W/2))**2 + ((y-H/2)/(H/2))**2)
    m = np.clip(1-.55*np.clip(d-.45, 0, None), .25, 1)
    return cv2.merge([(m*255).astype(np.uint8)]*3)
@functools.lru_cache(None)
def _graos():
    r = np.random.default_rng(7); o = []
    for _ in range(6):
        n = r.normal(0, 4.0, (H, W)).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .7)*1.7
        o.append((cv2.merge([np.clip(n, 0, 40).astype(np.uint8)]*3), cv2.merge([np.clip(-n, 0, 40).astype(np.uint8)]*3)))
    return o
def acabamento(f, n):
    f = cv2.multiply(f, _vinh(), scale=1/255)
    p, m = _graos()[(n//2) % 6]
    return cv2.subtract(cv2.add(f, p), m)

def tratar(img, ganho=.92):
    """dessatura ~70%, contraste suave"""
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    f = cv2.addWeighted(img, .38, g, .62, 0)
    x = np.arange(256)/255.
    lut = np.clip((x*.82 + .18*(3*x*x-2*x**3))*ganho*255 + 3, 0, 255).astype(np.uint8)
    return cv2.LUT(f, lut)

@functools.lru_cache(None)
def fundo_base():
    r = np.random.default_rng(3); w, h = int(W*1.15), int(H*1.15)
    n = sum(cv2.resize(r.normal(0, 1, (h//k+2, w//k+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)*a
            for k, a in ((3, 1.0), (17, 1.0), (90, 2.2), (260, 3.2)))
    b = np.clip(np.stack([16+n*1.1, 15+n*1.1, 15+n*1.2], -1), 3, 60)
    # papel datilografado abstrato com tarjas de censura (identidade do canal)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); R = random.Random(11); y = 40; bar = []
    while y < h-20:
        x = 60
        while x < w-60:
            ln = R.randint(18, 120)
            if R.random() < .09: bar.append((x, y-10, x+ln*2, y+10))
            else: d.line([x, y, x+ln, y], fill=255, width=3)
            x += ln+R.randint(10, 28)
        y += R.choice([31, 31, 31, 66])
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255*13
    for r in bar: a[max(0, r[1]):r[3], r[0]:r[2]] = -13
    b = b+a[..., None]*np.clip(.75+n*.12, .2, 1.3)[..., None]
    return np.clip(b, 2, 70).astype(np.uint8)
def fundo(t):
    b = fundo_base(); dx = (b.shape[1]-W); dy = b.shape[0]-H
    x, y = dx*(.5+.45*np.sin(t*.11)), dy*(.5+.45*np.cos(t*.09))
    f = cv2.warpAffine(b, np.float32([[1, 0, -x], [0, 1, -y]]), (W, H))
    return f

# ---------- texto ----------
def quebra(txt, f, larg):
    out = []
    for par in txt.split('\n'):
        l = ''
        for p in par.split(' '):
            if l and f.getlength(l+' '+p) > larg: out.append(l); l = p
            else: l = (l+' '+p) if l else p
        out.append(l)
    return out
class Texto:
    """Texto pré-desenhado: alfa + cor. Centralizado em (cx, cy)."""
    def __init__(s, txt, tam=70, cor=BRANCO, fnt='serif', larg=.72, esp=1.35, alinha='c', aberto=0):
        tam = int(tam*S); f = fonte(fnt, tam); larg = (W*(.86 if V else larg))
        if aberto: txt = '\n'.join((' ').join(l) if 0 else l for l in txt.split('\n'))
        ls = quebra(txt, f, larg); lh = int(tam*esp)
        w = int(max(f.getlength(l) for l in ls))+int(tam*.8); h = lh*len(ls)+int(tam*.5)
        im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); s.linhas = []
        for i, l in enumerate(ls):
            lw = f.getlength(l); x = (w-lw)/2 if alinha == 'c' else tam*.4
            d.text((x, lh*i+(lh-tam)/2+tam*.1), l, font=f, fill=255); s.linhas.append((x, lh*i, lw, lh, l))
        s.a = np.asarray(im); s.cor = cor; s.w, s.h, s.f, s.tam = w, h, f, tam
    def por(s, q, cx, cy, op=1., esc=1., cor=None, recorte=None):
        if op <= .003: return q
        a = s.a
        if recorte is not None: a = a.copy(); a[:, int(s.w*recorte):] = 0
        w, h = s.w*esc, s.h*esc; x0, y0 = cx-w/2, cy-h/2
        X0, Y0, X1, Y1 = max(0, int(x0)-1), max(0, int(y0)-1), min(W, int(x0+w)+2), min(H, int(y0+h)+2)
        if X1 <= X0 or Y1 <= Y0: return q
        m = cv2.warpAffine(a, np.float32([[esc, 0, x0-X0], [0, esc, y0-Y0]]), (X1-X0, Y1-Y0), flags=cv2.INTER_LINEAR)
        return mistura(q, m, X0, Y0, cor or s.cor, op)
def mistura(q, m, x, y, cor, op=1.):
    r = q[y:y+m.shape[0], x:x+m.shape[1]]
    k = (m.astype(np.float32)*(op/255.))[..., None]
    r[:] = (r*(1-k)+np.float32(cor)*k).astype(np.uint8)
    return q
def ret(q, x0, y0, x1, y1, cor, op=1.):
    x0, y0, x1, y1 = [int(round(v)) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
    if x1 > x0 and y1 > y0:
        r = q[y0:y1, x0:x1]; r[:] = cv2.addWeighted(r, 1-op, np.full_like(r, cor), op, 0)
    return q
def sombra(q, y0, y1, op=.6):
    """faixa escura suave para leitura de texto sobre imagem"""
    y0, y1 = int(max(0, y0)), int(min(H, y1)); n = y1-y0
    k = (1-op*np.sin(np.linspace(0, np.pi, n))**.6)[:, None, None].astype(np.float32)
    q[y0:y1] = (q[y0:y1]*k).astype(np.uint8); return q
def carimbo(txt, tam=64, cor=VERM, ang=-7):
    tam = int(tam*S); f = fonte('monob', tam); w = int(f.getlength(txt)+tam*1.1); h = int(tam*1.75)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); e = max(3, tam//11)
    d.rectangle([e, e, w-e-1, h-e-1], outline=235, width=e); d.text((tam*.55, tam*.2), txt, font=f, fill=235)
    im = im.rotate(-ang, expand=True, resample=Image.BICUBIC); a = np.asarray(im).astype(np.float32)
    r = np.random.default_rng(5); n = cv2.resize(r.random((a.shape[0]//4+1, a.shape[1]//4+1)).astype(np.float32), a.shape[::-1])
    t = Texto.__new__(Texto); t.a = (a*np.clip(.45+n*.9, 0, 1)).astype(np.uint8); t.h, t.w = a.shape; t.cor = cor
    return t
ETQ = {}
def etiqueta(q, op=1.):
    k = (W, H)
    if k not in ETQ: ETQ[k] = Texto('DRAMATIZATION', 26 if not V else 34, PAPEL, 'monob', esp=1.2)
    e = ETQ[k]; x = (48 if not V else 40); y = H-64 if not V else 1500
    ret(q, x, y-e.h*.62, x+e.w+8, y+e.h*.58, PRETO, .6*op); ret(q, x, y-e.h*.62, x+4, y+e.h*.58, AMBAR, op)
    return e.por(q, x+4+e.w/2, y, .95*op)

# ---------- planos ----------
def imagem(arq, z0=1.02, z1=1.09, foco=(.5, .5), foco2=None, recon=True, ganho=.92, escuro=0, flip=False):
    """Ken Burns. foco = ponto da imagem (0-1) no centro do zoom."""
    im = cv2.imread(arq if arq.startswith('/') else f'{RAIZ}/episodios/ep001/{arq}')
    if im is None: raise FileNotFoundError(arq)
    if flip: im = im[:, ::-1]
    im = tratar(im, ganho*(1-escuro)); h, w = im.shape[:2]; cob = max(W/w, H/h)
    esc = cob*max(z0, z1)
    if esc < .8: im = cv2.resize(im, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA); h, w = im.shape[:2]; cob = max(W/w, H/h)
    f2 = foco2 or foco
    def p(t, d):
        k = t/d; k = .15*ease(k)+.85*k; e = cob*(z0+(z1-z0)*k)
        fx, fy = foco[0]+(f2[0]-foco[0])*k, foco[1]+(f2[1]-foco[1])*k
        tx = np.clip(W/2-fx*w*e, W-w*e, 0); ty = np.clip(H/2-fy*h*e, H-h*e, 0)
        q = cv2.warpAffine(im, np.float32([[e, 0, tx], [0, e, ty]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return etiqueta(q) if recon else q
    return p

def video(arq, z0=1.0, z1=1.05, foco=(.5, .5), ini=0., vel=None, ganho=.92, recon=True):
    """Vídeo de reconstituição esticado para caber no plano (mistura de quadros vizinhos)."""
    cap = cv2.VideoCapture(f'{RAIZ}/episodios/ep001/{arq}'); fps = cap.get(5) or 24; Q = []
    while True:
        ok, f = cap.read()
        if not ok: break
        if 'R11' in arq: f = f[14:-14, 32:-32]  # bordas escuras do original
        h, w = f.shape[:2]
        if V: c = int(h*W/H*1.12); x = int(np.clip(foco[0]*w-c/2, 0, w-c)); f = f[:, x:x+c]
        Q.append(tratar(f, ganho))
    if not Q: raise FileNotFoundError(arq)
    h, w = Q[0].shape[:2]; cob = max(W/w, H/h); util = len(Q)/fps-ini-.08
    def p(t, d):
        v = vel or min(1., util/d); i = min(len(Q)-1.001, (ini+t*v)*fps); a = int(i); fr = i-a
        im = Q[a] if fr < .04 else cv2.addWeighted(Q[a], 1-fr, Q[a+1], fr, 0)
        e = cob*(z0+(z1-z0)*t/d); fx = .5 if V else foco[0]
        tx = np.clip(W/2-fx*w*e, W-w*e, 0); ty = np.clip(H/2-foco[1]*h*e, H-h*e, 0)
        q = cv2.warpAffine(im, np.float32([[e, 0, tx], [0, e, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return etiqueta(q) if recon else q
    return p

def documento(arq, rets, legenda=None, t_zoom=None, t_luz=None, pagina=None, ocup=.62, dur_zoom=1.6):
    """Página inteira -> aproxima -> destaque âmbar varrendo as linhas. rets em px da página."""
    im = cv2.imread(f'{RAIZ}/episodios/ep001/fontes/paginas/{arq}.png', 0)
    if pagina: x0, y0, x1, y1 = pagina; im = im[y0:y1, x0:x1]; rets = [(a-x0, b-y0, c-x0, d-y0) for a, b, c, d in rets]
    h, w = im.shape
    r = np.random.default_rng(2)
    man = sum(cv2.resize(r.normal(0, a, (h//k+2, w//k+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for k, a in ((400, 7), (120, 3), (3, 2.2)))
    g = np.clip(im.astype(np.float32), 26, 236)/236.
    pg = np.stack([np.clip((c*.93+man)*g, 0, 255) for c in PAPEL], -1).astype(np.uint8)
    B = 40; pg = cv2.copyMakeBorder(pg, B, B, B, B, cv2.BORDER_CONSTANT, value=(12, 11, 11))
    pir = [pg]
    while min(pir[-1].shape[:2]) > 900: pir.append(cv2.resize(pir[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    R = [(a+B, b+B, c+B, d+B) for a, b, c, d in rets]
    cx = (min(a[0] for a in R)+max(a[2] for a in R))/2; cy = (min(a[1] for a in R)+max(a[3] for a in R))/2
    larg = max(a[2] for a in R)-min(a[0] for a in R); alt = max(a[3] for a in R)-min(a[1] for a in R)
    ocup = .9 if V else ocup
    e1 = min(W*ocup/larg, H*.5/alt, (W*(1.05 if V else .86))/min(w, larg*1.35) if not V else 9)
    e0 = min(H*(.80 if V else .92)/h, W*.92/w)
    leg = Texto(legenda, 30 if not V else 36, PAPEL, 'mono', larg=.9, esp=1.4) if legenda else None
    def p(t, d):
        tz = t_zoom if t_zoom is not None else min(2.2, d*.3); tl = t_luz if t_luz is not None else tz+dur_zoom-.2
        k = ease((t-tz)/dur_zoom); drift = 1+.012*t
        e = np.exp(np.log(e0)*(1-k)+np.log(e1)*k)*drift
        px = (w/2+B)*(1-k)+cx*k; py = (h/2+B)*(1-k)+cy*k
        n = 0
        while n < len(pir)-1 and e*2**(n+1) <= 1.0: n += 1
        en = e*2**n; hn, wn = pir[n].shape[:2]; sx = wn/pg.shape[1]; sy = hn/pg.shape[0]
        oy = H/2-(20 if leg and not V else 0)
        M = np.float32([[e/sx, 0, W/2-px*e], [0, e/sy, oy-py*e]])
        q = cv2.warpAffine(pir[n], M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(12, 11, 11))
        tot = sum(a[2]-a[0] for a in R); ac = 0; av = ease((t-tl)/max(.9, .5*len(R)))*tot
        for a in R:
            c = min(1, max(0, (av-ac)/(a[2]-a[0]))); ac += a[2]-a[0]
            if c <= 0: continue
            pad = (a[3]-a[1])*.18
            x0, y0 = (a[0]-pad-px)*e+W/2, (a[1]-pad-py)*e+oy; x1, y1 = x0+(a[2]-a[0]+2*pad)*e*c, (a[3]+pad-py)*e+oy
            X0, Y0, X1, Y1 = [int(v) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
            if X1 > X0 and Y1 > Y0:
                z = q[Y0:Y1, X0:X1]; z[:] = cv2.multiply(z, np.full_like(z, (70, 178, 240)), scale=1/255)
        # escurece o resto quando destaca
        f = .30*ease((t-tl)/.8)
        if f > .01:
            ys = (min(a[1] for a in R)-py)*e+oy-20*S; ye = (max(a[3] for a in R)-py)*e+oy+20*S
            rampa = np.clip(np.maximum(ys-np.arange(H), np.arange(H)-ye)/(90*S), 0, 1)
            q = (q*(1-f*rampa)[:, None, None]).astype(np.uint8)
        q = cv2.convertScaleAbs(q, alpha=.90)
        if leg:
            y = H-58 if not V else 1500; o = fade(t, .5)
            ret(q, W/2-leg.w/2-10, y-leg.h*.55, W/2+leg.w/2+10, y+leg.h*.5, PRETO, .78*o); leg.por(q, W/2, y, o)
        return q
    return p

def textos(itens, zoom=.02, linha=None):
    """itens: (txt, t_ini, dy, {opções de Texto}, {'fim':t, 'letra':bool}). dy em px (1080) a partir do centro."""
    pr = [(Texto(i[0], **(i[3] if len(i) > 3 else {})), i[1], i[2]*S*(1.15 if V else 1), i[4] if len(i) > 4 else {}) for i in itens]
    cy = H/2 if not V else H*.42
    def p(t, d):
        q = fundo(t); e = 1+zoom*t/d
        for tx, ti, dy, o in pr:
            a = fade(t, ti, .4, o.get('fim'))
            if o.get('letra'): tx.por(q, W/2, cy+dy*e, 1. if t > ti else 0, e, recorte=lin((t-ti)/o['letra']))
            else: tx.por(q, W/2, cy+dy*e+10*(1-ease((t-ti)/.6)), a, e)
        if linha: lt, ldy, lw = linha; l = lw*S*ease((t-lt)/.8); ret(q, W/2-l, cy+ldy*S*e-1.5, W/2+l, cy+ldy*S*e+1.5, AMBAR, .9)
        return q
    return p

def contador(v0, v1, rot, t0, dc, ap=None, sub=None, t_sub=0, pref='', fmt='{:,}'):
    r = Texto(rot, 46, PAPEL, 'serif'); s2 = Texto(sub, 34, PAPEL, 'mono') if sub else None
    ns = {}
    def p(t, d):
        q = fundo(t); k = 1-(1-lin((t-t0)/dc))**3; n = int(round(v0+(v1-v0)*k))
        if n not in ns: ns[n] = Texto(pref+fmt.format(n), 230, AMBAR, 'serif', larg=.95, esp=1.2)
        e = 1+.025*t/d; cy = (H/2 if not V else H*.42)
        ns[n].por(q, W/2, cy-60*S, fade(t, max(0, t0-.5) if ap is None else ap), e); r.por(q, W/2, cy+(115*S)*e, fade(t, max(0, t0-.2) if ap is None else ap+.2), e)
        if s2: s2.por(q, W/2, cy+(210*S)*e, fade(t, t_sub), e)
        return q
    return p

# ---------- mapas ----------
@functools.lru_cache(None)
def geo(nome):
    """lista de (props, [aneis em lon/lat], bbox)"""
    o = []
    for f in json.load(open(f'{RAIZ}/assets/mapas/{nome}.geojson'))['features']:
        g = f['geometry']
        if not g: continue
        ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for pol in ps:
            a = np.array(pol[0], np.float64); o.append((f['properties'], a, a.min(0), a.max(0)))
    return o
def merc(lat): return np.degrees(np.log(np.tan(np.pi/4+np.radians(np.clip(lat, -84, 84))/2)))
URSS = {'RUS','UKR','BLR','KAZ','UZB','TKM','KGZ','TJK','GEO','ARM','AZE','LTU','LVA','EST','MDA'}
_glow = {}
def ponto(q, x, y, r=9, op=1., cor=AMBAR):
    R = int(r*7)
    if R not in _glow:
        a = np.linspace(-1, 1, 2*R+1, dtype=np.float32); d = np.sqrt(a[None]**2+a[:, None]**2)
        _glow[R] = np.clip(1-d, 0, 1)**2.4*.75
    x0, y0 = int(x)-R, int(y)-R; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0+2*R+1), min(H, y0+2*R+1)
    if X1 <= X0 or Y1 <= Y0: return q
    m = _glow[R][Y0-y0:Y1-y0, X0-x0:X1-x0, None]*op; z = q[Y0:Y1, X0:X1]
    z[:] = np.clip(z+np.float32(cor)*m, 0, 255).astype(np.uint8)
    if op > .3: cv2.circle(q, (int(x*16), int(y*16)), int(r*op*16), tuple(int(c*.4+255*.6) for c in cor[:3]) if cor == AMBAR else cor, -1, cv2.LINE_AA, 4)
    return q
def mapa(cam, pontos=(), acende=(), rota=None, estados=False, titulo=None):
    """cam: [(t, lon, lat, largura_em_graus)]; pontos: (lon,lat,rotulo,t,dx,dy); acende: (conj_iso, t, rotulo, lon, lat); rota: (a, b, t, dur)"""
    pol = geo('ne_50m_admin_1_states_provinces_lakes') if estados else geo('ne_110m_admin_0_countries')
    pais = geo('ne_110m_admin_0_countries') if not estados else [x for x in geo('ne_50m_land')]
    P = [(pr, np.stack([a[:, 0], merc(a[:, 1])], 1), (lo[0], merc(lo[1])), (hi[0], merc(hi[1]))) for pr, a, lo, hi in pol]
    L = [(np.stack([a[:, 0], merc(a[:, 1])], 1), (lo[0], merc(lo[1])), (hi[0], merc(hi[1]))) for pr, a, lo, hi in pais] if estados else []
    lagos = [(np.stack([a[:, 0], merc(a[:, 1])], 1), (lo[0], merc(lo[1])), (hi[0], merc(hi[1]))) for pr, a, lo, hi in geo('ne_10m_lakes') if (hi-lo).max() > .12] if estados else []
    rot = [Texto(p[2], 34, BRANCO, 'interb' if 0 else 'serif', esp=1.3) for p in pontos]
    ra = [Texto(a[2], 40, BRANCO, 'serif') if a[2] else None for a in acende]
    tit = Texto(titulo[0], 30, PAPEL, 'mono') if titulo else None
    def camera(t):
        c = cam
        if t <= c[0][0]: return c[0][1:]
        for a, b in zip(c, c[1:]):
            if t < b[0]:
                k = ease((t-a[0])/(b[0]-a[0])); return (a[1]+(b[1]-a[1])*k, a[2]+(b[2]-a[2])*k, np.exp(np.log(a[3])*(1-k)+np.log(b[3])*k))
        return c[-1][1:]
    def p(t, d):
        lo, la, larg = camera(t); larg = larg*(1-.03*t/d); e = (W if not V else W*1.45)/larg; my = merc(la)
        q = np.empty((H, W, 3), np.uint8); q[:] = (17, 14, 12)
        cyy = H/2 if not V else H*.42
        def tela(x, y): return (x-lo)*e+W/2, cyy-(y-my)*e
        bx0, bx1 = lo-W/2/e, lo+W/2/e; by0, by1 = my-(H-cyy)/e, my+cyy/e
        def vis(a, b): return not (b[0] < bx0 or a[0] > bx1 or b[1] < by0 or a[1] > by1)
        def pts(a): return np.round(np.stack([(a[:, 0]-lo)*e+W/2, cyy-(a[:, 1]-my)*e], 1)*16).astype(np.int32)[None]
        # grade
        passo = 20 if larg > 60 else 5 if larg > 12 else 1
        for g in np.arange(np.floor(bx0/passo)*passo, bx1, passo): x = int(tela(g, 0)[0]); cv2.line(q, (x, 0), (x, H), (27, 24, 22), 1)
        for g in np.arange(-80, 81, passo):
            m = merc(g)
            if by0 < m < by1: y = int(tela(0, m)[1]); cv2.line(q, (0, y), (W, y), (27, 24, 22), 1)
        for a, l0, h0 in L:
            if vis(l0, h0): cv2.fillPoly(q, pts(a), (34, 31, 29), cv2.LINE_AA, 4)
        for pr, a, l0, h0 in P:
            if not vis(l0, h0): continue
            z = pts(a); cor = np.array((38, 35, 33) if not estados else (40, 37, 35), np.float32)
            for (iso, ta, *_), in zip(acende):
                if pr.get('ADM0_A3', pr.get('adm0_a3')) in iso or pr.get('name') in iso: cor = cor+(np.array((36, 92, 126), np.float32)-cor)*fade(t, ta, .9)*(.86+.14*np.sin(t*2))
            cv2.fillPoly(q, z, tuple(float(c) for c in cor), cv2.LINE_AA, 4)
            cv2.polylines(q, z, True, (112, 118, 122) if not estados else (92, 97, 100), 1, cv2.LINE_AA, 4)
        for a, l0, h0 in lagos:
            if vis(l0, h0): cv2.fillPoly(q, pts(a), (17, 14, 12), cv2.LINE_AA, 4)
        for a, r in zip(acende, ra):
            if r: x, y = tela(a[3], merc(a[4])); r.por(q, x, y, fade(t, a[1]+.2))
        if rota:
            (ax, ay), (bx, by), tr, dr = rota; k = ease((t-tr)/dr)
            if k > 0:
                s = np.linspace(0, k, 60); x0, y0 = tela(ax, merc(ay)); x1, y1 = tela(bx, merc(by))
                arc = -.18*np.hypot(x1-x0, y1-y0); X = x0+(x1-x0)*s; Y = y0+(y1-y0)*s+arc*4*s*(1-s)
                cv2.polylines(q, np.round(np.stack([X, Y], 1)*16).astype(np.int32)[None], False, AMBAR, 3, cv2.LINE_AA, 4)
                if k < 1: ponto(q, X[-1], Y[-1], 6)
        for i, (pp, r) in enumerate(zip(pontos, rot)):
            o = fade(t, pp[3], .5)
            if o <= 0: continue
            x, y = tela(pp[0], merc(pp[1]))
            o *= lin((x+40)/120)*lin((W+40-x)/120)
            if o <= .01: continue
            an = ((t-pp[3])*.55) % 1
            cv2.circle(q, (int(x), int(y)), int(10+55*an), tuple(int(c*(1-an)*.7+20*an) for c in AMBAR), 1, cv2.LINE_AA)
            ponto(q, x, y, 9, o); X = x+pp[4]*S; Y = y+pp[5]*S
            X = np.clip(X, r.w/2+20, W-r.w/2-20); ret(q, X-r.w/2+6, Y-r.h*.4, X+r.w/2-6, Y+r.h*.42, PRETO, .55*o); r.por(q, X, Y, o)
        if tit: tit.por(q, W/2, H-90 if not V else H*.72, fade(t, titulo[1]))
        return q
    return p

# ---------- linha do tempo ----------
def linha_tempo(marcos, cam, extra=None, passo=1, larg_ano=150):
    """marcos: (ano_fracionado, titulo, sub, t_acende, lado); cam: [(t, ano, larg_ano)]"""
    tm = [(Texto(m[1], 46, AMBAR, 'monob', larg=.8), Texto(m[2], 36, BRANCO, 'serif', larg=.36, esp=1.4)) for m in marcos]
    anos = {}
    def camera(t):
        if t <= cam[0][0]: return cam[0][1:]
        for a, b in zip(cam, cam[1:]):
            if t < b[0]: k = ease((t-a[0])/(b[0]-a[0])); return a[1]+(b[1]-a[1])*k, a[2]+(b[2]-a[2])*k
        return cam[-1][1:]
    def p(t, d):
        q = fundo(t); an, la = camera(t); la *= S; an += .02*t/d*200/la*2; y = int(H/2 if not V else H*.42)
        X = lambda a: W/2+(a-an)*la
        x0, x1 = max(0, X(1950.5)), min(W, X(2027.2)); ret(q, x0, y-1, x1, y+1.5, PAPEL, .75)
        for a in range(max(1951, int(an-W/2/la)-1), min(2027, int(an+W/2/la)+2)):
            x = X(a); g = a % 5 == 0; mostra = la > 90 or g or (la > 45)
            ret(q, x-1, y-(16 if g else 9), x+1, y+(16 if g else 9), PAPEL, .6)
            if mostra and not any(abs(a-int(m[0])) < 1 and t > m[3]-.1 for m in marcos):
                if a not in anos: anos[a] = Texto(str(a), 26, PAPEL, 'mono')
                anos[a].por(q, x, y+44*S, .55)
        for m, (a, b) in zip(marcos, tm):
            o = fade(t, m[3], .5); x = X(m[0])
            if o <= 0 or x < -500 or x > W+500: continue
            s = m[4]*S; h = 150*S*ease((t-m[3])/.6)
            ret(q, x-1, y-h if m[4] < 0 else y, x+1, y if m[4] < 0 else y+h, AMBAR, .9); ponto(q, x, y, 10, o)
            yy = y-h-(b.h+a.h)/2-8 if m[4] < 0 else y+h+(b.h+a.h)/2+8
            a.por(q, x, yy-b.h/2, o); b.por(q, x, yy+a.h/2, o)
        return q
    return p

def sobre(plano, itens, faixa=None, zoom=0):
    """textos por cima de outro plano"""
    pr = [(Texto(i[0], **(i[3] if len(i) > 3 else {})), i[1], i[2], i[4] if len(i) > 4 else {}) for i in itens]
    def p(t, d):
        q = plano(t, d)
        for tx, ti, y, o in pr:
            a = fade(t, ti, .4, o.get('fim')); Y = H*y
            if a > 0: sombra(q, Y-tx.h*1.1, Y+tx.h*1.1, .62*a); tx.por(q, W/2, Y, a)
        return q
    return p

def preto(t, d): return np.full((H, W, 3), PRETO, np.uint8)

class Cena:
    """planos: [(t_inicio, plano, {'corte':True})] — transição curta de 0,3 s, exceto corte seco"""
    def __init__(s, planos, dur): s.p = planos; s.dur = dur
    def quadro(s, t):
        i = max(k for k, x in enumerate(s.p) if x[0] <= t+1e-6); X = .3
        def um(k):
            t0 = s.p[k][0]; t1 = s.p[k+1][0]+X if k+1 < len(s.p) else s.dur
            return s.p[k][1](t-t0, t1-t0)
        q = um(i); dt = t-s.p[i][0]
        if i and dt < X and not (len(s.p[i]) > 2 and s.p[i][2].get('corte')):
            k = ease(dt/X); q = cv2.addWeighted(um(i-1), 1-k, q, k, 0)
        return q
def mistura_seg(q, m, cx, cy, cor, op=1.):
    """mistura máscara centralizada, recortando nas bordas"""
    x0, y0 = int(cx-m.shape[1]/2), int(cy-m.shape[0]/2); X0, Y0 = max(0, x0), max(0, y0)
    X1, Y1 = min(W, x0+m.shape[1]), min(H, y0+m.shape[0])
    if X1 > X0 and Y1 > Y0: mistura(q, m[Y0-y0:Y1-y0, X0-x0:X1-x0], X0, Y0, cor, op)
    return q
