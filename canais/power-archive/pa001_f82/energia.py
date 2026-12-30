# motor de energia do Short: cenas de ação em vídeo, transições com movimento, tranco, letreiros que batem na tela (lido por montar.py)
AMAR = hx('#FFC23A')
@functools.lru_cache(6)
def ia_(arq, i): im = cv2.imread(f'{AQ}render/ia/{arq}/{i+1:03d}.jpg'); assert im is not None, (arq, i); return im
def acao(arq, ini=0., z=1.0, z1=1.08, f0=(.5, .5), f1=None, vel=1.25, trem=5, etq=True):
    """cena gerada (24 qps; vel 1.25 = um quadro novo por quadro do vídeo). f0→f1 = ponto no centro da tela"""
    f1 = f1 or f0
    def d(q, t, D, n):
        i = min(120, max(0, int(round((ini+t*vel)*24)))); im = ia_(arq, i); k = t/max(D, .01); e = (z+(z1-z)*k)*1.03; fx, fy = f0[0]+(f1[0]-f0[0])*k, f0[1]+(f1[1]-f0[1])*k
        tr = trem if not isinstance(trem, tuple) else trem[0]+(trem[1]-trem[0])*k; dx, dy = tr*np.sin(n*1.9)+tr*.6*np.sin(n*3.1), tr*np.cos(n*2.3); X = np.clip(W/2-fx*W*e+dx, W-W*e, 0); Y = np.clip(H/2-fy*H*e+dy, H-H*e, 0)
        p = cv2.warpAffine(im, np.float32([[e, 0, X], [0, e, Y]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        p = (p-128)*1.08+128; g = p.mean(-1, keepdims=True); p = g+(p-g)*1.08; y = np.arange(H, dtype=np.float32); s = (1-.35*np.clip((y-1050)/400, 0, 1))[:, None, None]
        q[:] = np.clip(p*s*vinh(W, H)+grao(n//2 % 5)*.6, 0, 255).astype(np.uint8)
        if etq: esc(q, 'SIMULATION', 54, 345, 32, OFF, 'mono', .8, 'e', .8)
    d.classe = 'ia'; return d
def borra(q, dx, dy):
    """borrão de movimento barato"""
    L = max(abs(dx), abs(dy)); k = int(L) | 1
    if k < 3: return
    s = cv2.resize(q, (W//2, H//2), interpolation=cv2.INTER_AREA); k = max(3, (k//2) | 1); s = cv2.blur(s, (k, 1) if abs(dx) > abs(dy) else (1, k)); q[:] = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
def entra(pl, tipo='zoom', forca=1., saida=True):
    """começo do plano com movimento: zoom, esq, dir, cima, flash"""
    def d(q, t, D, n):
        pl(q, t, D, n); k = np.exp(-t*15)*forca
        if k > .03:
            if tipo == 'zoom' or tipo == 'flash':
                a = q.astype(np.float32)*0
                for j in range(4): z = 1+k*(.30+.07*j); a += cv2.warpAffine(q, np.float32([[z, 0, W/2*(1-z)], [0, z, 850*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR)
                q[:] = (a/4).astype(np.uint8)
            else:
                dx, dy = dict(esq=(1, 0), dir=(-1, 0), cima=(0, 1))[tipo]; X, Y = dx*k*W*.55, dy*k*H*.4
                q[:] = cv2.warpAffine(q, np.float32([[1, 0, X], [0, 1, Y]]), (W, H), borderMode=cv2.BORDER_REFLECT_101); borra(q, X*.45, Y*.45)
            if tipo == 'flash': q[:] = cv2.addWeighted(q, 1, np.full_like(q, 255), .22*k, 0)
        r = D-t
        if saida and 0 < r < .10: z = 1+.16*(1-r/.10); q[:] = cv2.warpAffine(q, np.float32([[z, 0, W/2*(1-z)], [0, z, 850*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR)
    d.classe = pl.classe; return d
def pancada(pl, *ts, f=1.):
    """tranco + zoom seco em cada instante"""
    def d(q, t, D, n):
        pl(q, t, D, n)
        for t0 in ts:
            a = t-t0
            if 0 <= a < .4: s = np.exp(-a*10)*f; z = 1+.10*s; dx, dy = 22*s*np.sin(a*85), 18*s*np.cos(a*71); q[:] = cv2.warpAffine(q, np.float32([[z, 0, W/2*(1-z)+dx], [0, z, 850*(1-z)+dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    d.classe = pl.classe; return d
def letrao(q, linhas, t, y, op=1.):
    """letreiro que cai na tela: vem grande e bate. linhas = [(texto, tamanho, cor)]"""
    j = lin(t/.13); e = 1+1.1*(1-j)**2; o = j*op; Y = y
    if t < 0: return
    for txt, tam, c in linhas:
        while tx(txt, tam).shape[1] > W-70: tam -= 6
        esc(q, txt, W/2+(9*np.exp(-t*9)*np.sin(t*90) if t > .13 else 0), 960+(Y-960)*e, tam, c, op=o, sombra=.95, esca=e*(1+.02*t)); Y += tam*1.06
def bate(pl, t0, linhas, y=1290, fim=99):
    def d(q, t, D, n): pl(q, t, D, n); letrao(q, linhas, t-t0, y, 1-ease((t-fim)/.12))
    d.classe = pl.classe; return d
def carimbo(pl, t0, txt='NOPE.', y=1000):
    def d(q, t, D, n):
        pl(q, t, D, n)
        if t < t0: return
        j = lin((t-t0)/.12)**2; a = tx(txt, 230, 'mono'); a = cv2.copyMakeBorder(a, 24, 24, 40, 40, cv2.BORDER_CONSTANT); cv2.rectangle(a, (8, 8), (a.shape[1]-9, a.shape[0]-9), 255, 15); h, w = a.shape; m = cv2.getRotationMatrix2D((w/2, h/2), 8, 1)+np.float32([[0, 0, 60], [0, 0, 90]])
        L = cv2.warpAffine(a, m, (w+120, h+180)); G = cv2.warpAffine(np.full_like(a, 255), m, (w+120, h+180)); z = min(1, 1010/L.shape[1])*(1+1.2*(1-j)); L, G = [cv2.resize(b, None, fx=z, fy=z) for b in (L, G)]; X, Y = W/2-L.shape[1]/2, y-L.shape[0]/2; mist(q, G, X, Y, GRAF, .8*j); mist(q, L, X, Y, VERM, j)
    d.classe = pl.classe; return d
def selo(pl, txt, t0=0., y=430, cor=VERM, tam=64):
    """faixa cheia que desliza"""
    def d(q, t, D, n):
        pl(q, t, D, n); k = sai((t-t0)/.16)
        if t >= t0: w = tx(txt, tam).shape[1]+50; X = -w+(w+54)*k; cx(q, X, y-tam*.8, X+w, y+tam*.8, cor, .95); esc(q, txt, X+25, y, tam, OFF, al='e')
    d.classe = pl.classe; return d
def inclina():
    """mapa deitado, como visto de um avião"""
    M_ = cv2.getPerspectiveTransform(np.float32([(-60, 150), (W+60, 150), (W*.84, 1240), (W*.16, 1240)]), np.float32([(0, 0), (W, 0), (W, H*.80), (0, H*.80)]))
    def f(q): q[:] = cv2.warpPerspective(q, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return f
def desde(pl, off):
    def d(q, t, D, n): pl(q, t+off, D+off, n)
    d.classe = pl.classe; return d
def citacao(arq, ini, marca):
    """trecho EXATO da história oficial sobre a cena escurecida; o destaque varre as linhas"""
    LN = ['“In 1953, however, the Fifth', 'Air Force reviewed conflicting', 'testimony and officially stated', 'that Lieutenant Hudson, 68th', 'Fighter All-Weather Squadron,', 'had destroyed the first', 'Communist aircraft in Korea.”']; base = acao(arq, ini, 1.25, 1.45, etq=False, vel=.35)
    def d(q, t, D, n):
        base(q, t, D, n); q[:] = (cv2.resize(cv2.GaussianBlur(cv2.resize(q, (W//6, H//6)), (0, 0), 3), (W, H))*.42).astype(np.uint8); k = sai(t/.25); e = 1+.05*t/D; Y0 = 440+260*(1-k)
        cx(q, 40, Y0-120, W-40, Y0+7*88+110, OFF, .95*k); cx(q, 40, Y0-120, 56, Y0+7*88+110, VERM, k); esc(q, 'OFFICIAL U.S. AIR FORCE HISTORY', 84, Y0-70, 34, VERM, 'mono', k, 'e')
        for i, s in enumerate(LN):
            y = Y0+20+i*88; w = tx(s, 58, 's').shape[1]-10; p = lin((t-marca-(i-3)*.28)/.3) if i >= 3 else 0
            if p > 0: cx(q, 78, y-38, 78+(w+10)*p, y+40, AMAR, .75)
            esc(q, s, 84, y, 58, GRAF, 's', k, 'e')
        esc(q, 'R. F. Futrell, The USAF in Korea 1950-1953', 84, Y0+20+7*88+18, 28, GRAF, 'mono', .8*k, 'e')
    d.classe = 'doc'; return d
