"""Quadros, ícones e efeitos do canal (Padrão visual v2). Vale para todos os episódios.
Tudo devolve um plano do motor: plano(t, dur) -> quadro. Quem embrulha outro plano (icone, glitch, tremor...) pode ser encadeado."""
import os, functools
import numpy as np, cv2
import motor as m
from motor import Texto, ease, lin, fade, ret, PRETO, PAPEL, BRANCO, AMBAR, VERM
TINTA = (30, 34, 38); VERDE = (92, 132, 74); FIO = (38, 38, 178)
CLARO = (150, 188, 208)      # papel envelhecido

# ---------- base ----------
def herda(p, base, faz=None):
    """p embrulha base: mantém tipo, classe, recorte automático e sons. faz(plano_novo, dt) refaz o embrulho nos cortes automáticos."""
    for k in ('tipo', 'eh_recon', 'classe', 'fonte'):
        if hasattr(base, k): setattr(p, k, getattr(base, k))
    if faz and hasattr(base, 'variar'): p.variar = lambda v, dt: faz(base.variar(v, dt), dt)
    p.sons = lambda d: base.sons(d) if hasattr(base, 'sons') else []
    return p
def _mais(p, extra):
    s0 = p.sons; p.sons = lambda d: s0(d)+[e for e in extra if e[0] >= 0]; return p
def cola(q, im, a, cx, cy, esc=1., ang=0., op=1.):
    """cola imagem BGR com alfa (0-255) centralizada, com escala e rotação"""
    h, w = im.shape[:2]; M = cv2.getRotationMatrix2D((w/2, h/2), ang, esc); c, s = abs(M[0, 0]), abs(M[0, 1])
    W2, H2 = int(w*c+h*s)+2, int(h*c+w*s)+2; X0, Y0 = int(cx-W2/2), int(cy-H2/2); x0, y0 = max(0, X0), max(0, Y0); x1, y1 = min(m.W, X0+W2), min(m.H, Y0+H2)
    if x1 <= x0 or y1 <= y0: return q
    M[0, 2] += cx-w/2-x0; M[1, 2] += cy-h/2-y0
    I = cv2.warpAffine(im, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); A = cv2.warpAffine(a, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR)
    k = (A.astype(np.float32)*(op/255))[..., None]; z = q[y0:y1, x0:x1]; z[:] = (z*(1-k)+I*k).astype(np.uint8); return q
@functools.lru_cache(64)
def papel(w, h, sem=1, cor=CLARO):
    """folha envelhecida, com manchas e borda gasta"""
    w, h = int(w), int(h); r = np.random.default_rng(sem)
    n = sum(cv2.resize(r.normal(0, a, (h//k+2, w//k+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for k, a in ((160, 7), (50, 4), (3, 2.5)))
    y, x = np.mgrid[:h, :w].astype(np.float32); b = np.minimum(np.minimum(x, w-x), np.minimum(y, h-y)); s = 1-.30*np.exp(-b/26)
    im = np.clip((np.float32(cor)[None, None]+n[..., None])*s[..., None], 0, 255).astype(np.uint8)
    return im, np.full((h, w), 255, np.uint8)
def mesa(t):
    """fundo escuro de mesa de investigação"""
    return m.fundo(t)
_sb = {}
def sombra_de(q, cx, cy, w, h, ang=0, op=.55):
    k = (int(w)//8, int(h)//8)
    if k not in _sb: a = np.zeros((int(h)//4+30, int(w)//4+30), np.uint8); a[15:-15, 15:-15] = 255; _sb[k] = cv2.GaussianBlur(a, (0, 0), 5)
    a = _sb[k]; return cola(q, np.zeros((*a.shape, 3), np.uint8), a, cx+7, cy+11, 4., ang, op)
def escrito(txt, x, y, q, tam=34, cor=TINTA, fnt='mono', op=1., larg=None, alinha='e', recorte=None):
    """texto já guardado, alinhado à esquerda em (x, y centro)"""
    k = (txt, tam, cor, fnt, larg, m.W, alinha)
    if k not in _tx: _tx[k] = Texto(txt, tam, cor, fnt, larg=larg or .9, alinha='e' if alinha == 'e' else 'c')
    T = _tx[k]; return T.por(q, x+T.w/2-T.tam*.4 if alinha == 'e' else x, y, op, recorte=recorte)
_tx = {}

# ---------- ícones ----------
ICONES = dict(provado='PROVEN', falso='FALSE', alegado='ALLEGED', sem_resposta='UNKNOWN', a_favor='', contra='', pista='', documento='', dinheiro='', tempo='', aprovado='', negado='', confirmado='', aponta_dir='', aponta_esq='', aponta_cima='', aponta_baixo='', atencao='', voce='', acordo='', desculpas='')
MAOS = {'aprovado', 'negado', 'confirmado', 'aponta_dir', 'aponta_esq', 'aponta_cima', 'aponta_baixo', 'atencao', 'voce', 'acordo', 'desculpas'}
@functools.lru_cache(None)
def _ic(nome):
    a = cv2.imread(f'{m.RAIZ}/assets/icones/{nome}.png', -1); c = a[..., :3].astype(np.float32); g = c.mean(2, keepdims=True); c = np.clip((g+(c-g)*.82)*.93, 0, 255).astype(np.uint8)
    if nome in ('a_favor', 'contra'):      # ícone cinza: disco claro atrás
        A = a[..., 3:].astype(np.float32)/255; d = np.zeros(a.shape[:2], np.uint8); cv2.circle(d, (256, 256), 250, 255, -1, cv2.LINE_AA)
        c = (np.float32(PAPEL)*(1-A)+np.float32((40, 40, 40))*A).astype(np.uint8); return cv2.pyrDown(c), cv2.pyrDown(d)
    return cv2.pyrDown(c), cv2.pyrDown(a[..., 3])
def pop(k):
    """escala com salto curto: 0 -> 1,18 -> 1"""
    k = lin(k); return 1+.42*np.exp(-5*k)*np.sin(9*k)-np.exp(-14*k) if k < 1 else 1.
def desenha_icone(q, nome, cx, cy, tam, t, ti, fim=None):
    if t < ti or (fim is not None and t > fim+.2): return q
    im, a = _ic(nome); e = pop((t-ti)/.38)*(1 if fim is None else 1-ease((t-fim)/.18)); 
    if e <= .02: return q
    bal = 1.5*np.sin((t-ti)*2.2); s = tam*m.S/256*e; cola(q, np.zeros_like(im), cv2.GaussianBlur(a, (0, 0), 7), cx+4, cy+7, s, bal, .5); return cola(q, im, a, cx, cy, s, bal)
def icone(plano, nome, ti=.2, x=None, y=None, tam=150, fim=None):
    """ícone com 'pop' por cima de um plano. x, y em fração da tela; padrão: canto superior direito."""
    assert nome in ICONES, nome
    if m.V and getattr(plano, 'classe', None) == 'doc': return plano      # na vertical o documento ocupa a tela toda: ícone cobriria o texto
    def p(t, d):
        X = x if x is not None else (.915 if not m.V else .86); Y = y if y is not None else (.15 if not m.V else .13)
        return desenha_icone(plano(t, d), nome, X*m.W, Y*m.H, tam, t, ti, fim)
    p = herda(p, plano, lambda n, dt: icone(n, nome, ti-dt, x, y, tam, None if fim is None else fim-dt)); p.icones = getattr(plano, 'icones', [])+[(nome, ti)]
    return _mais(p, [(ti, 'pop')])

# ---------- efeitos ----------
def glitch(plano, ti, d=.2):
    """falha digital de 0,2 s (palavras 'secret', 'destroyed', 'classified')"""
    def p(t, D):
        q = plano(t, D)
        if not ti <= t < ti+d: return q
        r = np.random.default_rng(int(t*30)); f = 1-abs((t-ti)/d-.4); s = int(m.W*.014*f)+3; q = q.copy()
        q[..., 2] = np.roll(q[..., 2], s, 1); q[..., 0] = np.roll(q[..., 0], -s, 1)
        for _ in range(7): y = int(r.integers(0, m.H-20)); h = int(r.integers(8, m.H//9)); q[y:y+h] = np.roll(q[y:y+h], int(r.integers(-1, 2)*m.W*.05*f+r.integers(-9, 9)), 1)
        y = int(r.integers(0, m.H-60)); q[y:y+int(m.H*.02)] = cv2.add(q[y:y+int(m.H*.02)], (46, 40, 36, 0)); return q
    return _mais(herda(p, plano, lambda n, dt: glitch(n, ti-dt, d)), [(ti, 'glitch')])
def tremor(plano, ti, f=13, d=.34):
    """tremor de câmera curto, só em impacto forte"""
    def p(t, D):
        q = plano(t, D)
        if not ti <= t < ti+d: return q
        k = (1-(t-ti)/d)**2*f*m.S; u = (t-ti)*30; dx, dy = k*np.sin(u*2.1), k*np.cos(u*2.7)
        return cv2.warpAffine(q, np.float32([[1.02, 0, dx-.01*m.W], [0, 1.02, dy-.01*m.H]]), (m.W, m.H), borderMode=cv2.BORDER_REPLICATE)
    return herda(p, plano, lambda n, dt: tremor(n, ti-dt, f, d))
def _luz(h, w, k, sem):
    y, x = np.mgrid[:h, :w].astype(np.float32); r = np.random.default_rng(sem); o = np.zeros((h, w, 3), np.float32)
    for i in range(4):
        cx = w*(-.35+1.7*k+.28*(i-1.5)*r.uniform(.6, 1.2)); cy = h*r.uniform(.1, .9); s = w*r.uniform(.12, .24)
        o += np.exp(-(((x-cx)/s)**2+((y-cy)/(h*.9))**2))[..., None]*np.float32([(18, 80, 235), (40, 130, 250), (90, 190, 255), (20, 60, 210)][i])*.75
    return o
def vazamento(plano, d=.75, ti=0., sem=1):
    """vazamento de luz alaranjada cruzando a tela (troca de ato)"""
    def p(t, D):
        q = plano(t, D); k = (t-ti)/d
        if not 0 <= k < 1: return q
        o = _luz(54, 96, k, sem)*np.sin(np.pi*min(1, k*1.15+.12))**.8; o = cv2.resize(o, (m.W, m.H), interpolation=cv2.INTER_CUBIC)
        return np.clip(255-(255-q.astype(np.float32))*(255-np.clip(o, 0, 255))/255, 0, 255).astype(np.uint8)
    return _mais(herda(p, plano), [(max(0, ti), 'filme')])
def queimado(plano, d=.7, sem=2):
    """a película queima e revela o plano (troca de ato)"""
    r = np.random.default_rng(sem); N = sum(cv2.resize(r.normal(0, a, (k, k*2)).astype(np.float32), (240, 136), interpolation=cv2.INTER_CUBIC) for k, a in ((3, 1.), (7, .5), (20, .22)))
    y, x = np.mgrid[:136, :240].astype(np.float32); N = N-np.hypot((x-150)/110, (y-60)/70)*1.1; N = (N-N.min())/(N.max()-N.min())
    def p(t, D):
        q = plano(t, D); k = t/d
        if k >= 1: return q
        c = cv2.resize(N, (m.W, m.H), interpolation=cv2.INTER_CUBIC)-(1-ease(k)*1.35); f = q.astype(np.float32); den = np.clip(c/.05, 0, 1)[..., None]
        bri = np.exp(-(c/.07)**2)[..., None]*np.float32((70, 160, 255)); esc = np.float32((10, 16, 26)); return np.clip(esc*(1-den)+f*den+bri, 0, 255).astype(np.uint8)
    return _mais(herda(p, plano), [(0, 'filme')])
def bate_carimbo(plano, txt, ti, y=.62, x=.5, tam=92, ang=-7, cor=VERM):
    """carimbo que bate com tremor. Só sobre cartela, nunca sobre documento verdadeiro."""
    assert getattr(plano, 'classe', None) != 'doc', 'carimbo sobre documento verdadeiro é proibido'
    c = m.carimbo(txt, tam, cor, ang)
    def p(t, d):
        q = plano(t, d)
        if t >= ti: k = ease((t-ti)/.10); c.por(q, x*m.W, (y if not m.V else y-.08)*m.H, .96*k, 1.9-.9*k)
        return q
    return tremor(_mais(herda(p, plano, None), [(ti+.05, 'carimbo')]), ti+.08)

# ---------- texto de máquina ----------
def datilo(itens, bg=None, folha=False, cps=26):
    """texto de máquina de escrever. itens: (texto, t_ini, dy, {tam, cor}). folha=True: sobre papel envelhecido."""
    fd = m.planos_fundo(bg); L = [(Texto(i[0], **{**dict(tam=60, fnt='monob', cor=TINTA if folha else BRANCO), **(i[3] if len(i) > 3 else {})}), i[1], i[2]*m.S, len(i[0])) for i in itens]
    larg = max(x[0].w for x in L)+150*m.S; alt = (max(x[2]+x[0].h/2 for x in L)-min(x[2]-x[0].h/2 for x in L))+130*m.S; mei = (max(x[2]+x[0].h/2 for x in L)+min(x[2]-x[0].h/2 for x in L))/2
    def p(t, d):
        q = fd(t, d) if bg else mesa(t); cy = m.H*(.5 if not m.V else .42)
        if folha: k = ease(t/.35); a = -1.2+.25*np.sin(t*.5); im, al = papel(min(larg, m.W*.94), alt); sombra_de(q, m.W/2, cy+mei+(1-k)*200, im.shape[1], im.shape[0], a, .5*k); cola(q, im, al, m.W/2, cy+mei+(1-k)*200, 1+.02*t/d, a, k)
        for T, ti, dy, n in L:
            if t < ti: continue
            k = lin((t-ti)*cps/n); lt = len(T.linhas)
            if lt == 1: T.por(q, m.W/2, cy+dy, 1, recorte=k)
            else:
                g = k*lt; i = min(lt-1, int(g)); lh = T.linhas[0][3]; a = T.a.copy(); a[int((i+1)*lh):] = 0; a[int(i*lh):int((i+1)*lh)+4, int(T.linhas[i][0]+T.linhas[i][2]*(g-i))+4:] = 0; m.mistura_seg(q, a, m.W/2, cy+dy, T.cor)
            if k < 1 and lt == 1: X = m.W/2-T.w/2+T.w*k; ret(q, X, cy+dy-T.tam*.5, X+T.tam*.5, cy+dy+T.tam*.42, AMBAR, .9)
        return q
    p.sons = lambda d: [(max(0, x[1]), 'maquina') for x in itens]; p.classe = 'graf'; return p

# ---------- quadros ----------
def _cartao(q, cx, cy, w, h, t, ti, ang=0., sem=1, de=(0, 260), cor=CLARO):
    k = 1-(1-lin((t-ti)/.36))**3
    if k <= 0: return None
    im, a = papel(w, h, sem, cor); X, Y = cx+de[0]*(1-k), cy+de[1]*(1-k); A = ang+6*(1-k); sombra_de(q, X, Y, w, h, A, .5*k); cola(q, im, a, X, Y, 1, A, min(1, k*1.6)); return X, Y
def tres_cartoes(prov, aleg, desc, t0=(.1, .5, .9), bg=None, itens_t=None):
    """PROVEN x ALLEGED x UNKNOWN lado a lado. Cada lista: textos curtos; itens_t: tempos de cada texto por coluna. No máximo 1 ou 2 ícones por vez."""
    C = [('PROVEN', 'provado', (72, 118, 58), prov), ('ALLEGED', 'alegado', (28, 120, 190), aleg), ('UNKNOWN', 'sem_resposta', (60, 60, 150), desc)]; fd = m.planos_fundo(bg)
    def p(t, d):
        q = fd(t, d) if bg else mesa(t); S = m.S
        for i, (nm, ic, cor, L) in enumerate(C):
            if not m.V: w, h = 540, 640; cx, cy = m.W/2+(i-1)*590, m.H*.5
            else: w, h = 900, 420; cx, cy = m.W/2, m.H*.22+i*450
            r = _cartao(q, cx, cy, w, h, t, t0[i], 0, i+3)
            if not r: continue
            X, Y = r; ret(q, X-w/2+14, Y-h/2+14, X+w/2-14, Y-h/2+104, cor, .95); escrito(nm, X+(24 if not m.V else 0), Y-h/2+60, q, 46/S, BRANCO, 'monob', alinha='c')
            desenha_icone(q, ic, X-w/2+64, Y-h/2+58, 78/S, t, t0[i]+.25, fim=t0[2] if i == 0 else None)      # no máximo 2 ícones por vez
            for j, x in enumerate(L):
                ti = itens_t[i][j] if itens_t else t0[i]+.4+.35*j; o = fade(t, ti, .22)
                if o > 0: yy = Y-h/2+(195 if not m.V else 170)+j*(130 if not m.V else 92); ret(q, X-w/2+40, yy-9, X-w/2+54, yy+5, cor, o); escrito(x, X-w/2+76, yy, q, (33 if not m.V else 36)/S, TINTA, 'serif', o, larg=(w-120)/m.W)
        return q
    p.sons = lambda d: [(x, 'papel') for x in t0]+[(x+.25, 'pop') for x in t0]; p.classe = 'graf'; return p
def fluxo(niveis, bg=None):
    """fluxograma de cima para baixo. niveis: [[(texto, t, destaque?)...], ...]; setas se desenham do nível anterior."""
    fd = m.planos_fundo(bg); n = len(niveis); S = m.S
    T = [[Texto(x[0], (50 if len(l) == 1 else 38), AMBAR if len(x) > 2 and x[2] else BRANCO, 'monob' if len(l) == 1 else 'serif', larg=.5, esp=1.25) for x in l] for l in niveis]
    def pos(i, j):
        l = len(niveis[i]); y = m.H*(.15+.70*i/(n-1)) if not m.V else m.H*(.10+.62*i/(n-1)); x = m.W/2+(j-(l-1)/2)*(m.W*.27 if not m.V else m.W*.32); return x, y
    def p(t, d):
        q = fd(t, d) if bg else mesa(t)
        for i in range(1, n):
            for j, x in enumerate(niveis[i]):
                k = ease((t-x[1]+.35)/.4)
                if k <= 0: continue
                for a in range(len(niveis[i-1])):
                    if len(niveis[i-1]) > 1 and a != j: continue
                    x0, y0 = pos(i-1, a); x1, y1 = pos(i, j); y0 += T[i-1][a].h*.5; y1 -= T[i][j].h*.5+8; ym = (y0+y1)/2
                    P = np.array([(x0, y0), (x0, ym), (x1, ym), (x1, y1)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = np.linspace(0, s[-1]*k, 40); X = np.interp(L, s, P[:, 0]); Y = np.interp(L, s, P[:, 1])
                    cv2.polylines(q, np.round(np.stack([X, Y], 1)*16).astype(np.int32)[None], False, AMBAR, 3, cv2.LINE_AA, 4)
                    if k > .97: cv2.fillPoly(q, np.int32([[(x1-11, y1-14), (x1+11, y1-14), (x1, y1+4)]]), AMBAR, cv2.LINE_AA)
        for i, l in enumerate(niveis):
            for j, x in enumerate(l):
                o = ease((t-x[1])/.22)
                if o <= 0: continue
                cx, cy = pos(i, j); tx = T[i][j]; e = 1.12-.12*o; w, h = tx.w*e/2+14, tx.h*e/2; ret(q, cx-w, cy-h, cx+w, cy+h, (20, 19, 18), .92*o); cv2.rectangle(q, (int(cx-w), int(cy-h)), (int(cx+w), int(cy+h)), AMBAR if len(x) > 2 and x[2] else (96, 102, 106), 2, cv2.LINE_AA); tx.por(q, cx, cy, o, e)
        return q
    p.sons = lambda d: [(x[1], 'clique') for l in niveis for x in l]; p.classe = 'graf'; return p
@functools.lru_cache(24)
def _recorte(arq, w, h, foco):
    a = cv2.imread(arq if arq.startswith('/') else f'{m.RAIZ}/{arq}'); assert a is not None, arq
    ih, iw = a.shape[:2]; k = max(w/iw, h/ih)*foco[2]; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); ih, iw = a.shape[:2]
    x = int(np.clip(foco[0]*iw-w/2, 0, iw-w)); y = int(np.clip(foco[1]*ih-h/2, 0, ih-h)); a = a[y:y+h, x:x+w]; g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    s = np.float32((196, 226, 240))/255; return np.clip(cv2.addWeighted(a, .25, g, .75, 0)*s, 0, 255).astype(np.uint8)
def _silhueta(w, h):
    a = np.full((h, w, 3), (74, 86, 92), np.uint8); cv2.ellipse(a, (w//2, int(h*1.05)), (int(w*.44), int(h*.42)), 0, 0, 360, (26, 28, 30), -1, cv2.LINE_AA); cv2.ellipse(a, (w//2, int(h*.40)), (int(w*.17), int(h*.20)), 0, 0, 360, (26, 28, 30), -1, cv2.LINE_AA); return a
def ficha(nome, linhas, foto=None, foco=(.5, .4, 1.), t0=.05, tl=None, credito=None, bg=None):
    """ficha da pessoa: foto licenciada ou silhueta + nome, cargo, ano, destino. linhas: [(rótulo, texto)]; tl: tempo de cada linha."""
    tl = tl or [t0+.5+.45*i for i in range(len(linhas))]; fd = m.planos_fundo(bg)
    if not m.V: w, h, fw, fh = 1290, 640, 400, 500
    else: w, h, fw, fh = 980, 1180, 420, 500
    A = {}
    def base():
        if m.W not in A:
            im = papel(w, h, 11)[0].copy(); x, y = (62, 70) if not m.V else ((w-fw)//2, 60); im[y-10:y+fh+34, x-10:x+fw+10] = (226, 232, 234); im[y:y+fh, x:x+fw] = _recorte(foto, fw, fh, foco) if foto else _silhueta(fw, fh); im[70:74, x+fw+50:w-60] = 0 if m.V else im[70:74, x+fw+50:w-60]
            cx = x+fw//2+20; cv2.rectangle(im, (cx-9, y-44), (cx+9, y+34), (150, 152, 154), 3, cv2.LINE_AA); A[m.W] = im
        return A[m.W]
    def p(t, d):
        q = fd(t, d) if bg else mesa(t); k = 1-(1-lin((t-t0)/.42))**3
        if k <= 0: return q
        im = base().copy(); S = m.S; X, Y = (530, 120) if not m.V else (70, 700); W0, H0, V0 = m.W, m.H, m.V
        m.W, m.H = im.shape[1], im.shape[0]
        try:
            _cx = X; _esc(im, nome, X, Y, 60, TINTA, 'serif', 1, w-X-40); ret(im, X, Y+52, w-60, Y+55, VERM, .9)
            for i, ((r, x), ti) in enumerate(zip(linhas, tl)):
                o = lin((t-ti)/.12)
                if o <= 0: continue
                yy = Y+112+i*(104 if not m.V else 98); _esc(im, r, X, yy, 24, (70, 84, 96), 'mono', o, w-X-40); _esc(im, x, X, yy+42, 36, TINTA, 'monob', 1, w-X-40, lin((t-ti)*30/len(x)))
            if credito: _esc(im, credito, X if not V0 else 70, h-40, 20, (70, 84, 96), 'mono', 1, w-X-50)
        finally: m.W, m.H = W0, H0
        cy = m.H*(.5 if not m.V else .42); a = -1.6+7*(1-k)+.2*np.sin(t*.6); e = (.98+.035*t/d); sombra_de(q, m.W/2, cy+300*(1-k), w*e, h*e, a, .55*k); cola(q, im, np.full(im.shape[:2], 255, np.uint8), m.W/2, cy+300*(1-k), e, a, min(1, k*1.5)); return q
    p.sons = lambda d: [(t0, 'papel')]+[(x, 'maquina') for x in tl[:1]]; p.classe = 'foto' if foto else 'graf'; return p
_et = {}
def _esc(im, txt, x, y, tam, cor, fnt, op, larg, rec=None):
    k = (txt, tam, cor, fnt, int(larg))
    if k not in _et:
        s0, m.S = m.S, 1.0; W0, V0 = m.W, m.V; m.V = False
        while True:
            T = Texto(txt, tam, cor, fnt, larg=9, alinha='e')
            if T.w <= larg or tam < 16: break
            tam -= 2
        m.S = s0; m.V = V0; _et[k] = T
    T = _et[k]; T.por(im, x+T.w/2-T.tam*.4, y, op, recorte=rec)
def mural(itens, fios, cam, t0=0.):
    """mural de investigação. Plano maior que a tela; coordenadas em px (1920x1080 = 1 tela).
    itens: dict(tipo='foto'|'doc'|'nota', x, y, w, h, arq/foco ou txt, ang, t); fios: (i, j, t, dur); cam: [(t, x, y, zoom)]"""
    X0 = min(i['x']-i['w'] for i in itens)-500; Y0 = min(i['y']-i['h'] for i in itens)-500; X1 = max(i['x']+i['w'] for i in itens)+500; Y1 = max(i['y']+i['h'] for i in itens)+500; G = {}
    def prep():
        if m.W in G: return G[m.W]
        r = np.random.default_rng(8); hh, ww = int(Y1-Y0), int(X1-X0); f = cv2.resize(r.normal(0, 1, (hh//3, ww//3)).astype(np.float32), (ww, hh))*9+cv2.resize(r.normal(0, 1, (hh//90+2, ww//90+2)).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC)*7
        B = np.clip(np.float32((30, 44, 62))[None, None]*.72+f[..., None]*np.float32((.4, .6, .8)), 0, 255).astype(np.uint8); L = []
        for k, i in enumerate(itens):
            w, h = i['w'], i['h']
            if i['tipo'] == 'nota':
                im = papel(w, h, k+20, i.get('cor', CLARO))[0].copy(); W0, H0 = m.W, m.H; m.W, m.H = w, h; n = i['txt'].split('\n'); tm = i.get('tam', 40)
                for j, l in enumerate(n): T = _um(l, tm, w-30, i.get('fnt', 'monob')); T.por(im, w/2, h*.60+(j-(len(n)-1)/2)*tm*1.35)
                m.W, m.H = W0, H0
            else:
                im = np.full((h, w, 3), (222, 230, 233), np.uint8); b = 14 if i['tipo'] == 'foto' else 0; pe = 54 if i.get('leg') else b; im[b:h-pe, b:w-b] = _recorte(i['arq'], w-2*b, h-b-pe, i.get('foco', (.5, .4, 1.)))
                if i.get('leg'): W0, H0 = m.W, m.H; m.W, m.H = w, h; _um(i['leg'], 27, w-16, 'monob').por(im, w/2, h-27); m.W, m.H = W0, H0
            L.append(im)
        G[m.W] = (B, L); return G[m.W]
    alf = lambda t: 1.
    def p(t, d):
        B, L = prep(); c = cam
        if t <= c[0][0]: v = c[0][1:]
        elif t >= c[-1][0]: v = c[-1][1:]
        else:
            for a, b in zip(c, c[1:]):
                if t < b[0]: k = ease((t-a[0])/(b[0]-a[0])); v = [u+(z-u)*k for u, z in zip(a[1:], b[1:])]; break
        cx, cy, z = v; z = z*(1+.03*t/d)*(m.W/1920 if not m.V else .80); cx += 8*np.sin(t*.5)
        q = cv2.warpAffine(B, np.float32([[z, 0, m.W/2-(cx-X0)*z], [0, z, m.H*(.5 if not m.V else .42)-(cy-Y0)*z]]), (m.W, m.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); Cy = m.H*(.5 if not m.V else .42)
        for i, im in zip(itens, L):
            ti = i.get('t', -9); k = 1-(1-lin((t-ti)/.26))**3
            if k <= 0: continue
            x, y = m.W/2+(i['x']-cx)*z, Cy+(i['y']-cy)*z; e = z*(1.35-.35*k); sombra_de(q, x, y, i['w']*e, i['h']*e, i.get('ang', 0), .6*k); cola(q, im, np.full(im.shape[:2], 255, np.uint8), x, y, e, i.get('ang', 0), min(1, k*1.5))
        for a, b, ti, dr in fios:
            k = ease((t-ti)/dr)
            if k <= 0: continue
            A, C = itens[a], itens[b]; x0, y0 = m.W/2+(A['x']-cx)*z, Cy+(A['y']-A['h']/2+16-cy)*z; x1, y1 = m.W/2+(C['x']-cx)*z, Cy+(C['y']-C['h']/2+16-cy)*z; s = np.linspace(0, k, 40); X = x0+(x1-x0)*s; Y = y0+(y1-y0)*s+np.hypot(x1-x0, y1-y0)*.05*4*s*(1-s)
            for dx, cor, esp in ((4, (10, 10, 12), 5), (0, FIO, 4)): cv2.polylines(q, np.round(np.stack([X+dx, Y+dx*1.3], 1)*16).astype(np.int32)[None], False, cor, max(2, int(esp*z*1.1)), cv2.LINE_AA, 4)
        for i in itens:
            if t < i.get('t', -9)+.12: continue
            x, y = int(m.W/2+(i['x']-cx)*z), int(Cy+(i['y']-i['h']/2+16-cy)*z); r = int(11*z); cv2.circle(q, (x+3, y+5), r, (8, 8, 9), -1, cv2.LINE_AA); cv2.circle(q, (x, y), r, (44, 44, 188), -1, cv2.LINE_AA); cv2.circle(q, (x-r//3, y-r//3), max(1, r//3), (150, 150, 235), -1, cv2.LINE_AA)
        q = cv2.multiply(q, m._vinh(), scale=1/255); return cv2.multiply(q, m._vinh(), scale=1/255)
    p.sons = lambda d: [(i['t'], 'papel') for i in itens if i.get('t', -9) >= 0]+[(f[2], 'clique') for f in fios if f[2] >= 0]; p.classe = 'graf'; return p
def _um(l, tam, larg, fnt):
    s0, V0 = m.S, m.V; m.S = 1.; m.V = False
    while True:
        T = Texto(l, tam, TINTA, fnt, larg=99)
        if T.w-tam*.8 <= larg or tam < 14: break
        tam -= 2
    m.S, m.V = s0, V0; return T
def barras(dados, titulo=None, pref='$', bg=None):
    """barras de dinheiro. dados: (rótulo, valor, t)"""
    fd = m.planos_fundo(bg); mx = max(x[1] for x in dados); R = [Texto(x[0], 36, PAPEL, 'serif', larg=.34, alinha='e') for x in dados]; tt = Texto(titulo, 34, PAPEL, 'mono') if titulo else None; ns = {}
    def p(t, d):
        q = fd(t, d) if bg else mesa(t); n = len(dados); S = m.S; x0 = m.W*(.12 if not m.V else .07); L = m.W*(.56 if not m.V else .60); cy = m.H*(.52 if not m.V else .42); al = (190 if not m.V else 230)
        if tt: tt.por(q, m.W/2, cy-al*n/2-70*S, fade(t, .05, .2))
        for i, (r, v, ti) in enumerate(dados):
            k = 1-(1-lin((t-ti)/.8))**3
            if t < ti: continue
            y = cy+(i-(n-1)/2)*al; b = max(4, L*v/mx*k); ret(q, x0, y, x0+b, y+62*S, AMBAR if i == n-1 else (112, 128, 140), .95); R[i].por(q, x0+R[i].w/2-10, y-28*S, fade(t, ti, .15)); c = int(round(v*k/1000))*1000 if v >= 1000 else int(round(v*k))
            if (i, c) not in ns: ns[i, c] = Texto(f'{pref}{c:,}', 46, BRANCO, 'monob', larg=.6)
            T = ns[i, c]; T.por(q, x0+b+T.w/2+8, y+31*S, 1)
        return q
    p.sons = lambda d: [(x[2], 'contagem') for x in dados]; p.classe = 'graf'; return p
def pessoas(n, rot, t0=.1, dc=1.2, destaque=0, t_d=0, bg=None, porlinha=20):
    """gráfico de número de pessoas: bonequinhos que se acendem"""
    fd = m.planos_fundo(bg); T = Texto(rot, 44, BRANCO, 'serif'); 
    def p(t, d):
        q = fd(t, d) if bg else mesa(t); pl = porlinha if not m.V else max(6, porlinha//2); ln = int(np.ceil(n/pl)); s = min(m.W*.78/pl, m.H*.5/ln); k = lin((t-t0)/dc)*n; cy = m.H*(.44 if not m.V else .38)
        for i in range(int(k)):
            nl = min(pl, n-i//pl*pl); x = m.W/2+(i % pl-(nl-1)/2)*s; y = cy+(i//pl-(ln-1)/2)*s*1.05; c = AMBAR if i < destaque and t > t_d else (150, 160, 166); r = s*.16
            cv2.circle(q, (int(x*8), int((y-s*.2)*8)), int(r*8), c, -1, cv2.LINE_AA, 3); cv2.ellipse(q, (int(x), int(y+s*.32)), (int(s*.27), int(s*.36)), 0, 180, 360, c, -1, cv2.LINE_AA)
        T.por(q, m.W/2, cy+ln*s*.55+70*m.S, fade(t, t0+.2, .25)); return q
    p.sons = lambda d: [(t0, 'contagem')]; p.classe = 'graf'; return p
def seta(plano, a, b, ti, d=.35, cor=AMBAR, fim=None):
    """seta que se desenha de a até b (frações da tela) por cima de um plano"""
    def p(t, D):
        q = plano(t, D); k = ease((t-ti)/d)
        if k <= 0 or (fim and t > fim): return q
        x0, y0, x1, y1 = a[0]*m.W, a[1]*m.H, b[0]*m.W, b[1]*m.H; s = np.linspace(0, k, 30); c = .14*np.hypot(x1-x0, y1-y0); X = x0+(x1-x0)*s; Y = y0+(y1-y0)*s-c*4*s*(1-s)
        for o, e, cc in ((3, 10, (8, 8, 9)), (0, 7, cor)): cv2.polylines(q, np.round(np.stack([X+o, Y+o], 1)*16).astype(np.int32)[None], False, cc, e, cv2.LINE_AA, 4)
        an = np.arctan2(Y[-1]-Y[-2], X[-1]-X[-2]); P = [(X[-1]+22*np.cos(an), Y[-1]+22*np.sin(an))]+[(X[-1]+24*np.cos(an+u), Y[-1]+24*np.sin(an+u)) for u in (2.3, -2.3)]; cv2.fillPoly(q, np.int32([P]), cor, cv2.LINE_AA); return q
    return _mais(herda(p, plano, lambda n, dt: seta(n, a, b, ti-dt, d, cor, fim)), [(ti, 'clique')])
def tarjas(itens, bg=None, dt=.55):
    """trecho de relatório com tarjas de censura que deslizam e revelam. itens: (texto, t). Cartela nossa, não é documento."""
    fd = m.planos_fundo(bg); T = [(Texto(a, 58 if not m.V else 50, TINTA, 'serif', larg=.8), t) for a, t in itens]
    def p(t, d):
        q = fd(t, d) if bg else mesa(t); S = m.S; n = len(T); al = 128*S*(1.25 if m.V else 1); cy = m.H*(.5 if not m.V else .42); w = max(x.w for x, _ in T)+150*S; im, a = papel(min(w, m.W*.95), al*n+130*S, 7); k = ease(t/.35); e = 1+.03*t/d
        sombra_de(q, m.W/2, cy+(1-k)*160, im.shape[1], im.shape[0], -1, .5*k); cola(q, im, a, m.W/2, cy+(1-k)*160, e, -.6*0, k)
        for i, (x, ti) in enumerate(T):
            y = cy+(i-(n-1)/2)*al; x.por(q, m.W/2, y, k); r = ease((t-ti)/dt); x0 = m.W/2-x.w/2+14*S
            if r < 1: ret(q, x0+(x.w-28*S)*r, y-x.h*.36, x0+x.w-28*S, y+x.h*.36, (14, 13, 12), k)
        return q
    p.sons = lambda d: [(x[1], 'papel') for x in itens]; p.classe = 'graf'; return p
