# lista de planos do Starfish Prime (lido por montar.py)
FI = 'U.S. GOVERNMENT FILM, 1962'; EVENTOS, MUDO = [], []
AZ = hx('#9CC7D8'); hw, hh = W//2, H//2
def ilus(q): esc(q, 'ILLUSTRATION', 54, 345, 32, OFF, 'mono', .8, 'e', .8)
# ---------- espaço ----------
@functools.lru_cache(None)
def mapa_():
    m = np.zeros((1024, 2048), np.uint8)
    for f in json.load(open(RAIZ+'/assets/mapas/ne_50m_land.geojson'))['features']:
        g = f['geometry']; G = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in G: a = np.float32(p[0]); cv2.fillPoly(m, [np.int32(np.stack([(a[:, 0]+180)/360*2048, (90-a[:, 1])/180*1024], 1))], 255)
    r = np.random.default_rng(5); no = lambda s: cv2.resize(cv2.GaussianBlur(np.tile(r.normal(0, 1, (256, 512)).astype(np.float32), (1, 3)), (0, 0), s)[:, 512:1024], (2048, 1024))*s*2.2
    t = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32)[..., None]/255; rel = no(3)[..., None]; oc = np.float32((66, 46, 22))*(1+.12*rel); te = np.float32((66, 92, 84))*(1+.35*rel); a = oc*(1-t)+te*t
    c = no(9)+.7*no(4)+.35*no(2); c = np.clip((cv2.GaussianBlur(c, (0, 0), 1.5)-.5)*.55, 0, .62)[..., None]; return np.clip(a*(1-c)+np.float32((190, 186, 178))*c, 0, 255)
@functools.lru_cache(None)
def estrelas_():
    r = np.random.default_rng(9); a = np.zeros((hh+200, hw+200), np.float32)
    for _ in range(520): cv2.circle(a, (int(r.integers(0, hw+200)), int(r.integers(0, hh+200))), 0 if r.random() < .8 else 1, float(r.uniform(30, 190)), -1, cv2.LINE_AA)
    return a
@functools.lru_cache(None)
def parts_(N=7800):
    r = np.random.default_rng(62); return dict(L=1.18+r.gamma(2.1, .23, N).clip(0, 1.25), m=np.radians(r.uniform(6, 38, N)), w=r.uniform(1.6, 3.2, N), f=r.uniform(0, 6.28, N), l=r.uniform(0, 6.28, N), d=r.uniform(.25, .7, N), b=r.uniform(.5, 1.3, N))
def cam(lat, lon, r, la0, lo0):
    """ponto (lat, lon, raio) → x direita, y cima, z para nós"""
    x, Y, Z = r*np.cos(lat)*np.sin(lon-lo0), r*np.sin(lat), r*np.cos(lat)*np.cos(lon-lo0); return x, Y*np.cos(la0)-Z*np.sin(la0), Y*np.sin(la0)+Z*np.cos(la0)
def espaco(q, t, la=12., lo=-165., R=165., cx_=270., cy_=400., npart=0, corp=(70, 190, 255), brilho=1., luz=(-.55, .45, .7), gira=0., forca=1., vel=1.):
    """tudo em meia resolução: estrelas, Terra iluminada, partículas presas nas linhas do campo magnético"""
    la0, lo0 = np.radians(la), np.radians(lo+gira*t); dx, dy = int(100+30*np.sin(t*.12)), int(100+t*5) % 200; e = estrelas_()[dy:dy+hh, dx:dx+hw]; a = np.repeat(e[..., None], 3, 2)*np.float32((1.05, 1, .92)); a += np.float32((16, 11, 9))
    y, x = np.mgrid[:hh, :hw].astype(np.float32); X, Y = (x-cx_)/R, (cy_-y)/R; rr = X*X+Y*Y; d = np.sqrt(rr); L = np.float32(luz)/np.linalg.norm(luz)
    lado = np.clip((X*L[0]+Y*L[1])/(d+1e-3)*.5+.6, .12, 1); halo = np.exp(-np.clip(d-1, 0, None)*11)*lado; a += halo[..., None]*np.float32((190, 130, 60))*.75
    Z = np.sqrt(np.clip(1-rr, 0, 1)); sy = np.clip(Y*np.cos(la0)+Z*np.sin(la0), -1, 1); zz = Z*np.cos(la0)-Y*np.sin(la0); u = (np.degrees(lo0+np.arctan2(X, zz))+180) % 360/360*2047; v = (90-np.degrees(np.arcsin(sy)))/180*1023
    T = cv2.remap(mapa_(), np.float32(u), np.float32(v), cv2.INTER_LINEAR); s = np.clip(X*L[0]+Y*L[1]+Z*L[2], 0, 1); T = T*(.13+1.25*s**.8)[..., None]+((1-Z)**2.4*lado*150)[..., None]*np.float32((1.1, .75, .35)); m = np.clip((1-d)*R+.5, 0, 1)[..., None]; a = a*(1-m)+T*m
    if npart > 0:
        P = parts_(); k = min(int(npart*3), 7800); S = np.zeros((hh, hw), np.float32)
        for j, pb in enumerate((1., .55, .3)):
            tt = t*vel-j*.035; lm = P['m'][:k]*np.sin(P['w'][:k]*tt*1.5+P['f'][:k]); r = P['L'][:k]*np.cos(lm)**2; px, py, pz = cam(lm, P['l'][:k]+P['d'][:k]*tt*1.3, r, la0, lo0); ok = ~((pz < 0) & (px**2+py**2 < 1)) & (r > 1.01); xi, yi = np.round(cx_+px*R).astype(int), np.round(cy_-py*R).astype(int); ok &= (xi >= 1) & (yi >= 1) & (xi < hw-1) & (yi < hh-1); np.add.at(S, (yi[ok], xi[ok]), (P['b'][:k]*(.65+.35*np.clip(pz, -1, 1)))[ok]*pb)
        g = cv2.GaussianBlur(S, (0, 0), .75)*6.5+cv2.GaussianBlur(S, (0, 0), 7)*9*(k/7800)**.3; g = np.minimum(g*forca, 2.6); a += g[..., None]*np.float32(corp)*.62
    q[:] = np.clip(cv2.resize(np.clip(a*brilho, 0, 255).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.uint8)
def proj(la, lo, r, vla, vlo, R, cx_, cy_): x, y, z = cam(np.radians(la), np.radians(lo), r, np.radians(vla), np.radians(vlo)); return 2*(cx_+x*R), 2*(cy_-y*R), z
def brilho_(q, x, y, r, c, op=1.):
    x0, y0, x1, y1 = [int(v) for v in (max(0, x-r*3), max(0, y-r*3), min(W, x+r*3), min(H, y+r*3))]
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); g = np.exp(-((xx-x)**2+(yy-y)**2)/(r*r))*op; s = q[y0:y1, x0:x1]; s[:] = np.clip(s+g[..., None]*np.float32(c), 0, 255).astype(np.uint8)
def nota(q): q[:] = np.clip(q.astype(np.float32)*vinh(W, H)*sombra()+grao(0)*.5, 0, 255).astype(np.uint8)
def terra(etq=True, **f):
    """cada parâmetro pode ser número ou função do tempo k (0 a 1) e t"""
    def d(q, t, D, n): k = t/max(D, .01); espaco(q, t+f.get('t0', 0), **{a: (v(k, t) if callable(v) else v) for a, v in f.items() if a != 't0'}); nota(q); etq and ilus(q)
    d.classe = 'graf'; return d
# ---------- satélites ----------
@functools.lru_cache(None)
def cel_():
    m = np.zeros((512, 1024), np.float32)+.34
    for i in range(0, 1024, 32):
        for j in range(0, 512, 32):
            if (i//32+j//32) % 5 != 0: m[j+3:j+29, i+3:i+29] = .16; m[j+3:j+29, i+15:i+17] = .25
    m[236:252, :] = .75; m[258:276, :] = .7; m[236:276, ::24] = .1; return m
def telstar(q, x, y, R, t, viva=1., vir=.5):
    """esfera facetada com células solares e cintura de antenas; gira devagar"""
    n = int(R*2+6); yy, xx = np.mgrid[:n, :n].astype(np.float32); X, Y = (xx-n/2)/R, (n/2-yy)/R; rr = X*X+Y*Y; m = np.clip((1-np.sqrt(rr))*R, 0, 1); Z = np.sqrt(np.clip(1-rr, 0, 1)); c, s = np.cos(.35), np.sin(.35); X, Y = X*c+Y*s, Y*c-X*s
    qa = 9; la = np.arcsin(np.clip(Y, -1, 1)); lo = np.arctan2(X, Z)+t*vir; laq, loq = np.round(la*qa/np.pi*2)/(qa/np.pi*2), np.round(lo*12/np.pi)/12*np.pi; tex = cv2.remap(cel_(), np.float32((lo % (2*np.pi))/(2*np.pi)*1023), np.float32((.5-la/np.pi)*511), cv2.INTER_LINEAR)
    nx, ny, nz = np.cos(laq)*np.sin(loq-t*vir), np.sin(laq), np.cos(laq)*np.cos(loq-t*vir); luz = np.clip(-.5*nx+.5*ny+.72*nz, 0, 1); a = (tex*(.18+1.25*luz)+.9*luz**14)[..., None]*np.float32((225, 215, 205))*(.35+.65*viva)
    x0, y0 = int(x-n/2), int(y-n/2); u0, v0, u1, v1 = max(0, x0), max(0, y0), min(W, x0+n), min(H, y0+n)
    if u1 <= u0 or v1 <= v0: return
    sl = (slice(v0-y0, v1-y0), slice(u0-x0, u1-x0)); r = q[v0:v1, u0:u1]; r[:] = np.clip(r*(1-m[sl][..., None])+a[sl]*m[sl][..., None], 0, 255).astype(np.uint8)
def tambor(q, x, y, e, t, viva=1., pas=0, ang=.25):
    """satélite em forma de tambor (desenho genérico, com etiqueta)"""
    c, s = np.cos(ang), np.sin(ang); P = lambda a: np.round((np.float32((x, y))+np.float32(a)*e@np.float32(((c, s), (-s, c))))*16).astype(np.int32)[None]; f = .3+.7*viva; w, h = 95, 62
    for sg in ((-1, 1) if pas else ()):
        cv2.fillPoly(q, P([(sg*w, -5), (sg*(w+120), -30), (sg*(w+120), 32), (sg*w, 7)]), tuple(int(v*f) for v in (92, 66, 40)), cv2.LINE_AA, 4)
        for i in range(1, 4): cv2.polylines(q, P([(sg*(w+30*i), -8-6*i), (sg*(w+30*i), 9+6*i)]), False, tuple(int(v*f) for v in (150, 130, 110)), 2, cv2.LINE_AA, 4)
    for i in range(16):
        a, b = [np.sin((i+j)/16*np.pi-np.pi/2)*w for j in (0, 1)]; l = .22+.75*max(0, np.cos((i+.5)/16*np.pi-1.1))**1.5; g = (int(t*6)+i) % 2; cv2.fillPoly(q, P([(a, -h), (b, -h), (b, h), (a, h)]), tuple(int(min(255, v*l*f)) for v in ((235, 205, 175) if g else (190, 160, 130))), cv2.LINE_AA, 4)
    for v in (-22, 20): cv2.polylines(q, P([(-w, v), (w, v)]), False, tuple(int(z*f) for z in (60, 50, 44)), 3, cv2.LINE_AA, 4)
    th = np.linspace(0, 6.28, 40); cv2.fillPoly(q, P(np.stack([w*np.cos(th), -h+20*np.sin(th)], 1)), tuple(int(v*f) for v in (225, 222, 214)), cv2.LINE_AA, 4); cv2.polylines(q, P([(0, -h-6), (0, -h-95)]), False, tuple(int(v*f) for v in (205, 205, 200)), 4, cv2.LINE_AA, 4)
def lampada(q, x, y, on): brilho_(q, x, y, 30, (90, 255, 140) if on else (40, 40, 190), 1. if on else .35)
def sinal(q, y, t, morre, cor=(150, 235, 150)):
    """traço do sinal: bate até 'morre' e vira linha reta"""
    xs = np.arange(60, W-59, 6); tt = t-(W-60-xs)/420.; b = lambda u: np.exp(-((u % .55-.2)/.022)**2)*1.-.45*np.exp(-((u % .55-.27)/.03)**2); a = np.where(tt < morre, b(tt)*np.where(tt > morre-.7, .45+.4*np.sin(tt*31), 1), 0); p = np.stack([xs, y-120*a], 1).astype(np.int32)
    vivo = t < morre; c = cor if vivo else (70, 70, 215); cv2.polylines(q, [p], False, tuple(int(v*.35) for v in c), 14, cv2.LINE_AA); cv2.polylines(q, [p], False, c, 5, cv2.LINE_AA); brilho_(q, W-60, p[-1, 1], 22, c)
# ---------- cenas ----------
def faixas(lista, some=None):
    """tiras empilhadas de borda a borda: (filme, início, nome, instante em que acende, fy)"""
    N_ = len(lista); a_ = H//N_
    def d(q, t, D, n):
        q[:] = 6
        for i, (arq, ini, nome, t0, fy, vel) in enumerate(lista):
            Q = clipe_(arq); im = Q[min(len(Q)-1, max(0, int((ini+max(0, t-t0)*vel)*30)))]; e = max(W/im.shape[1], a_/im.shape[0])*(1.04+.05*t); h = im.shape[0]*e; Y = np.clip(a_/2-fy*h, a_-h, 0); k = sai((t-t0)/.12) if t >= t0 else .10
            p = cv2.warpAffine(im, np.float32([[e, 0, W/2-im.shape[1]*e/2], [0, e, Y]]), (W, a_), flags=cv2.INTER_CUBIC).astype(np.float32)*k
            if 0 <= t-t0 < .25: p += 120*np.exp(-(t-t0)*14)
            if some is not None: p *= 1-.9*ease((t-some)/.55)
            q[i*a_:(i+1)*a_] = np.clip(p*vinh(W, a_)+grao(n//2 % 5)[:a_]*.8, 0, 255).astype(np.uint8)
            if i: q[i*a_-3:i*a_+3] = GRAF
            if t >= t0 and nome: o = 1 if some is None else 1-ease((t-some)/.4); esc(q, nome, 54, (i+1)*a_-(110 if i < N_-1 else 470)-(0 if i < N_-1 else 0), 96, OFF, op=sai((t-t0)/.12)*o, al='e', sombra=.95)
        esc(q, FI, W/2, SY, 34, OFF, 'mono', .92, 'c', .95)
    d.classe = 'video'; return d
def sovietico(tp):
    """a Terra gira até a área de testes soviética (Nova Zembla)"""
    def d(q, t, D, n):
        k = sai(t/.9); la, lo = 20+32*k, -100+155*k; R = 210+40*k; espaco(q, t, la, lo, R, 270, 400, luz=(-.3, .5, .8)); nota(q); x, y, z = proj(74, 56, 1, la, lo, R, 270, 400)
        if t > tp:
            for j in range(3):
                u = ((t-tp)*1.1+j/3) % 1; cv2.circle(q, (int(x), int(y)), int(12+150*u), tuple(int(v*(1-u)) for v in VERM), int(9*(1-u))+1, cv2.LINE_AA)
            brilho_(q, x, y, 26, (110, 140, 255))
        selo_ = sai((t-.1)/.18); esc(q, 'SINCE SEPT 1961', W/2, 1130, 96, OFF, op=selo_, sombra=.9); ilus(q)
    d.classe = 'graf'; return d
def subida(t1, tm):
    """a linha do foguete sobe, o céu escurece, a Terra encurva; contador até 250 milhas"""
    def d(q, t, D, n):
        k = ease(t/t1); y = np.linspace(0, 1, H, dtype=np.float32)[:, None]; hz = 1250+330*k; r = 9000-6900*k; yy, xx = np.mgrid[:hh, :hw].astype(np.float32); di = np.sqrt((xx*2-W/2)**2+(yy*2-(hz+r))**2)-r; f = np.clip(1-k*1.25, 0, 1)
        ceu = np.exp(-np.clip(di, 0, None)/(110+900*f))[..., None]*np.float32((225, 165, 95))*(.55+.35*f); e = np.repeat(estrelas_()[60:60+hh, 60:60+hw, None], 3, 2)*(1-f); a = ceu+e*.9+8; m = np.clip(-di/3, 0, 1)[..., None]; t_ = np.float32((98, 66, 34))*(.35+.75*np.exp(di/260))[..., None]; a = a*(1-m)+t_*m; q[:] = np.clip(cv2.resize(a, (W, H)), 0, 255).astype(np.uint8)
        X = lambda s: 540+150*np.sin(s*1.15); Y = lambda s: hz-20-(hz-500)*s; s = np.linspace(0, k, 60); p = np.stack([X(s), Y(s)], 1); L = len(p)
        for i in range(L-1): c = i/L; cv2.line(q, tuple(int(v) for v in p[i]), tuple(int(v) for v in p[i+1]), tuple(int(60+v*c) for v in (120, 170, 195)), int(3+8*c), cv2.LINE_AA)
        brilho_(q, *p[-1], 34+6*np.sin(t*50), (160, 215, 255)); brilho_(q, *p[-1], 90, (40, 90, 160)); mi = int(round(250*k)); g = 1+.15*np.exp(-max(0, t-t1)*8)*(t > t1); q[:] = np.clip(q*sombra()+grao(n//2 % 5)*.5, 0, 255).astype(np.uint8)
        esc(q, f'{mi}', W/2, 1240, 280, AMAR if t >= t1 else OFF, sombra=.95, esca=g); esc(q, 'MILES UP', W/2, 1430, 120, sombra=.95)
        if t > t1: brilho_(q, *p[-1], 60+500*(t-t1), (190, 225, 255), .5*np.exp(-(t-t1)*5))
        ilus(q)
    d.classe = 'graf'; return d
@functools.lru_cache(None)
def pag_(a): im = cv2.imread(f'{AQ}fotos/{a}.png').astype(np.float32); return np.clip(im/255*np.float32((214, 230, 236)), 0, 255).astype(np.uint8)
def pagina(arq, credito, f0, f1, e1, marcas, tm, dm=.4, t1=.75, f2=None, t2=0):
    """página real: entra inteira girando, zoom seco no trecho, destaque âmbar varrendo. marcas em pixels da página"""
    def d(q, t, D, n):
        im = pag_(arq).copy()
        for i, (x0, y0, x1, y1) in enumerate(marcas):
            p = lin((t-tm-i*dm)/dm); w = int((x1-x0)*p)
            if w > 0: r = im[y0:y1, x0:x0+w]; r[:] = np.minimum(r, (r.astype(np.float32)*np.float32(AMAR)/255*1.12).clip(0, 255)).astype(np.uint8)
        k = ease((t-.18)/(t1-.18)); e = .60+(e1-.60)*k+.05*max(0, t-t1); cx0, cy0 = f0[0]+(f1[0]-f0[0])*k, f0[1]+(f1[1]-f0[1])*k; k2 = ease((t-t2)/.35) if f2 else 0; cx0, cy0 = (cx0+(f2[0]-cx0)*k2, cy0+(f2[1]-cy0)*k2) if f2 else (cx0, cy0); g = np.radians(-7*(1-sai(t/.5))-1.2*(1-k)); en = 900*(1-sai(t/.22)); c, s = np.cos(g)*e, np.sin(g)*e
        espaco(q, t, R=260, cx_=270, cy_=980, brilho=.5); M_ = np.float32([[c, -s, W/2-c*cx0+s*cy0], [s, c, 800+en-s*cx0-c*cy0]]); som_ = cv2.warpAffine(np.full(im.shape[:2], 255, np.uint8), M_, (W, H)); sb = cv2.GaussianBlur(cv2.resize(som_, (W//4, H//4)), (0, 0), 10); q[:] = (q*(1-.7*cv2.resize(sb, (W, H))[..., None]/255.)).astype(np.uint8)
        p = cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_AREA if e < .8 else cv2.INTER_CUBIC, borderValue=(0, 0, 0)); m = som_[..., None]/255.; y = np.arange(H, dtype=np.float32); es = ((1-.62*np.clip((y-1120)/170, 0, 1))*(1-.93*np.clip((430-y)/110, 0, 1)))[:, None, None]; q[:] = np.clip((q*(1-m)+p*m)*es, 0, 255).astype(np.uint8); esc(q, credito, W/2, SY, 34, OFF, 'mono', .95, 'c', .95)
    d.classe = 'doc'; return d
def encontro(tb, tn):
    """o satélite chega na hora da explosão: em cima o desenho, embaixo o clarão real de Mauna Loa"""
    def d(q, t, D, n):
        espaco(q, t+2, la=8, lo=-172, R=330, cx_=270, cy_=560, luz=(-.2, .9, .5)); nota(q); k = lin(t/tb); x = -140+720*k+150*max(0, t-tb); y = 640-150*np.sin(np.clip(k, 0, 1)*1.5); cv2.ellipse(q, (560, 1130), (700, 640), 0, 180, 360, tuple(int(v*.6) for v in OFF), 2, cv2.LINE_AA)
        tambor(q, x, y, 1.25, t); 
        if t > tn: esc(q, 'TRAAC', min(x, 760), y-190, 84, AMAR, op=lin((x-470)/60), sombra=.9)
        f = clipe_('mauna'); i = int((1.15+max(0, t-tb)*1.3)*30) if t > tb else 6; im = f[min(len(f)-1, i)]; e = W/im.shape[1]*1.15; b = cv2.warpAffine(im, np.float32([[e, 0, W/2-im.shape[1]*.56*e], [0, e, 760-im.shape[0]*e]]), (W, 760), flags=cv2.INTER_CUBIC); q[1160:] = np.clip(b*vinh(W, 760), 0, 255).astype(np.uint8); q[1156:1164] = GRAF
        if t > tb: a = t-tb; q[1160:] = np.clip(q[1160:]+110*np.exp(-a*9), 0, 255).astype(np.uint8); brilho_(q, 568, 1015, 70+260*min(a, 1), (190, 230, 255), 1.1*np.exp(-a*1.6))
        esc(q, FI, W/2, 1850, 30, OFF, 'mono', .85, 'c', .95); ilus(q)
    d.classe = 'graf'; return d
def silencio(tc):
    def d(q, t, D, n):
        espaco(q, t+5, la=0, lo=-120, R=150, cx_=420, cy_=760, npart=900, brilho=.55); nota(q); v = 1. if t < tc else .25; tambor(q, 540+14*np.sin(t), 640+10*np.cos(t*1.3), 1.9-.1*t/D, t if t < tc else tc, v); lampada(q, 620, 610, t < tc and np.sin(t*12) > -.2)
        sinal(q, 1080, t, tc); esc(q, 'TRAAC', W/2, 400, 100, AMAR if t < tc else tuple(int(v*.6) for v in OFF), sombra=.9); ilus(q)
        if t > tc: letrao(q, [('SILENT.', 230, VERM)], t-tc, 1310)
    d.classe = 'graf'; return d
def frota_(ts, tv):
    """a câmera corre ao lado dos satélites danificados e freia numa órbita vazia"""
    NM = [('ARIEL 1', 1), ('TRANSIT 4B', 0), ('TRAAC', 0)]
    def d(q, t, D, n):
        k = ease(t/tv); cam_ = 2900*k-60*(1-k); espaco(q, t+8, la=5, lo=-90-20*k, R=400, cx_=270-30*k, cy_=980, npart=1500, brilho=.8); nota(q)
        for i, (nm, pas) in enumerate(NM):
            x = 480+i*860-cam_; y = 700+(i % 2)*110; m = t < ts[i]
            if -500 < x < W+500: tambor(q, x, y, 1.75, t, 1. if m else (.25+.5*(np.sin(t*60) > .6)*np.exp(-(t-ts[i])*5)), pas, .2-.15*i); lampada(q, x+60, y-20, m); esc(q, nm, x, y+270, 92, AMAR if m else VERM, sombra=.95)
        x = 480+2900-cam_-0; x = 540+max(0, x-480)
        if x < W+400:
            for j in range(24): a = j*np.pi/12+t*.5; cv2.ellipse(q, (int(x), 740), (215, 215), 0, np.degrees(a), np.degrees(a)+8, OFF, 6, cv2.LINE_AA)
            esc(q, '?', x, 740, 300, AMAR, op=.8+.2*np.sin(t*6), sombra=.6)
        ilus(q)
    d.classe = 'graf'; return d
def lanca(tc):
    """calendário vira de 9 para 10 de julho; o Telstar sobe para dentro da nuvem"""
    def d(q, t, D, n):
        espaco(q, t+11, la=10, lo=-60, R=260, cx_=270, cy_=1010, npart=2200, brilho=.9); nota(q); k = sai(t/1.5); telstar(q, 400+20*np.sin(t), 1500-720*k, 190+75*k, t); v = lin((t-tc)/.22); x0, y0, w, h = 700, 420, 300, 300; cx(q, x0, y0, x0+w, y0+h, OFF, .97); cx(q, x0, y0, x0+w, y0+72, VERM, 1); esc(q, 'JULY', x0+w/2, y0+36, 50, OFF); esc(q, '9' if v < .5 else '10', x0+w/2, y0+185, 180, GRAF, esca=1.)
        if 0 < v < 1: h2 = int((h-72)*abs(1-2*v)); cx(q, x0, y0+72, x0+w, y0+72+(h-72-h2), GRAF, .85)
        esc(q, 'TELSTAR', 60, 460, 110, AMAR, al='e', op=sai(t/.2), sombra=.9); ilus(q)
    d.classe = 'graf'; return d
@functools.lru_cache(None)
def gotas_(): r = np.random.default_rng(77); return r.uniform(0, 1, (1700, 4))
def chuva(q, t, n):
    """partículas atravessando a tela em volta do satélite"""
    G = gotas_()[:int(n)]; cam_ = np.zeros((hh, hw), np.float32)
    for a, b, c, e in G:
        v = .35+.9*c; x = ((a+t*v) % 1.2-.1)*hw; y = (b*1.15-.1)*565+18*np.sin(t*2+e*9); L = 9+22*c; cv2.line(cam_, (int((x-L)*8), int((y-L*.22)*8)), (int(x*8), int(y*8)), float(.35+.6*c), 1, cv2.LINE_AA, 3)
    g = cv2.resize(cam_+cv2.GaussianBlur(cam_, (0, 0), 3)*1.5, (W, H))[..., None]; q[:] = np.clip(q+g*np.float32((60, 170, 235)), 0, 255).astype(np.uint8)
def medida(ta, tx_):
    """previsto x recebido na escala certa: 1 para cerca de 100"""
    def d(q, t, D, n):
        z = 1+.35*ease((t-ta)/1.2) if t > ta else 1; espaco(q, t+14, la=10, lo=-40, R=210, cx_=270, cy_=1130, npart=2600, brilho=.6); nota(q); chuva(q, t, 90+(1500*ease((t-ta)/max(.1, tx_-ta)) if t > ta else 0)); telstar(q, 540+10*np.sin(t*2), 590+12*np.cos(t*1.6), 225+14*np.sin(t*.8), t, vir=.9)
        base = 1085; un = 17.; h1 = un*sai((t-.3)/.4); cx(q, 150, base-h1, 430, base, AZ, 1); esc(q, 'PLANNED', 290, base+48, 62, AZ, sombra=.9)
        if t > ta: k = lin((t-ta)/max(.1, tx_-ta))**1.6; h2 = un*(1+99*k); cx(q, 650, max(0, base-h2), 930, base, VERM, .93); esc(q, 'RECEIVED', 790, base+48, 62, OFF, sombra=.9)
        cx(q, 90, base, W-90, base+5, OFF, .9); esc(q, 'TELSTAR COMMAND SYSTEM: RADIATION', W/2, SY, 38, OFF, 'mono', .95, sombra=.9)
        if t > tx_-.25: letrao(q, [('ABOUT 100x', 190, AMAR)], t-tx_+.25, 800)
        esc(q, 'SOURCE: BELL SYSTEM TECHNICAL JOURNAL, JULY 1963', W/2, 1500, 30, OFF, 'mono', .85, sombra=.9); ilus(q)
    d.classe = 'graf'; return d
def morte(tm, tfim):
    MS = ['JUL 1962', 'AUG 1962', 'SEP 1962', 'OCT 1962', 'NOV 1962', 'DEC 1962', 'JAN 1963', 'FEB 1963']
    def d(q, t, D, n):
        k = lin(t/tm); morto = t > tfim; v = 1. if t < tfim*.75 else (.35+.6*(np.sin(t*45) > 0) if not morto else .12); a = max(0, t-tfim); espaco(q, t+18, la=10+4*t, lo=-20-25*t, R=250, cx_=270, cy_=1000, npart=2400, brilho=.85-.3*min(1, a*2)); nota(q); telstar(q, 540, 700, (300-34*a)*(1+.04*np.sin(t)), min(t, tfim+a*.4), v); lampada(q, 540, 700-330+34*a, not morto and np.sin(t*14) > 0)
        esc(q, MS[min(7, int(k*7.99))], W/2, 1130, 130, AMAR if k >= 1 else OFF, sombra=.95); ilus(q)
        if morto: letrao(q, [('TELSTAR IS DEAD', 170, VERM)], a, 1300)
    d.classe = 'graf'; return d
def cancelado(tc):
    def d(q, t, D, n):
        p = min(t, tc); k = ease(p/tc); a = max(0, t-tc); espaco(q, t+22, la=-36, lo=-180, R=300, cx_=270, cy_=830, npart=2000, brilho=.7); nota(q); y250 = 830; cv2.line(q, (120, y250), (W-120, y250), AMAR, 4, cv2.LINE_AA); esc(q, '250 MILES', 130, y250-42, 54, AMAR, 'mono', al='e', sombra=.9); Y = 1180-660*k; ds = int(26)
        for yy in range(int(Y), 1180, ds): 
            j = np.random.default_rng(yy).normal(0, 1, 2)*150*a; cv2.line(q, (int(600+j[0]), int(yy+j[1])), (int(600+j[0]), int(yy+j[1]+14)), tuple(int(v*max(0, 1-a*1.6)) for v in OFF), 8, cv2.LINE_AA)
        if a == 0: brilho_(q, 600, Y, 36, (160, 215, 255))
        ilus(q)
    d.classe = 'graf'; return d
def restam(tf):
    """os anos correm; os pontos rareiam sem sumir"""
    def d(q, t, D, n):
        k = lin(t/tf); espaco(q, t+26, la=14, lo=-150+20*t, R=170, cx_=270, cy_=350, npart=2600-1900*k); nota(q); esc(q, str(min(1967, 1962+int(5.99*k))), W/2, 1045, 260, AMAR if k >= 1 else OFF, sombra=.95); ilus(q)
    d.classe = 'graf'; return d
def rebobina(tr):
    """tudo volta de ré, a câmera mergulha no Pacífico e cai no céu real de Mauna Loa um instante antes do clarão"""
    def d(q, t, D, n):
        if t >= tr:
            u = t-tr; im = clipe_('mauna')[min(24, int(u*30))]; e = 1920/im.shape[0]*(1.0+.35*(u/(D-tr))**2); X, Y = onde(im.shape[1], im.shape[0], e, .58, .7, 860); p = cv2.warpAffine(im, np.float32([[e, 0, X], [0, e, Y]]), (W, H), flags=cv2.INTER_CUBIC); moldura(q, p, n, FI); return
        k = t/tr; z = k**2.4; espaco(q, 28-8*t, la=14+3*z, lo=-110-59*k, R=185+620*z, cx_=270, cy_=400+30*z, npart=1500*(1-k)+60, vel=3.); nota(q); ilus(q)
        if k > .8: borra(q, 0, 60*(k-.8)/.2)
    d.classe = 'graf'; return d
def ceu(arq, ini, **k): return filme(arq, FI, ini=ini, **k)
# ---------- a sequência ----------
def planos():
    I = em; P = []; Z, FL = 'zoom', 'flash'
    def p(t, d, *sons): P.append((max(0, t-.04) if t > .1 else 0., d)); [EVENTOS.append((t+(s[1] if isinstance(s, tuple) else 0), s[0] if isinstance(s, tuple) else s)) for s in sons]
    m = lambda a, b: MUDO.append((a-.05, b-.05))
    # o clarão de verdade
    b = I('goes off'); p(0, bate(pancada(entra(ceu('laranja', 0, z=1.0, z1=1.22, fx=.52, vel=.8), FL, 1.4), .0, f=1.4), .02, [('NUCLEAR', 235, OFF), ('BOMB', 330, AMAR)], 1190, b-.02), ('impacto', 0)); m(0, b)
    a = I('The sky'); h = I('from Hawaii'); p(a, entra(ceu('raios', 4.6, z=1.1, z1=1.3, fx=.5, fy=.4), Z), 'whoosh')
    T_ = I('to Tonga')-h; g = I('The glow'); p(h, faixas([('mauna', 2.1, 'HAWAII', 0, .86, 1.), ('samoa', 2.6, 'SAMOA', T_*.6, .52, 1.), ('tonga', 5.5, 'TONGA', T_, .5, 1.)], g-h+.15), ('impacto_leve', 0), ('impacto_leve', T_)); m(h+.2, g)
    a = I('The problem'); w = I('So what'); p(a, bate(terra(npart=lambda k, t: 300+1100*k, R=lambda k, t: 120+50*sai(t/.6), gira=26.), I("doesn't")-a, [("DOESN'T.", 220, AMAR)], 1290, w-a-.05), 'zoom', ('impacto_leve', I("doesn't")-a)); m(I("doesn't"), w)
    p(w, terra(t0=1.4, npart=lambda k, t: 1400+800*k, R=lambda k, t: 170+190*ease(k), cy_=lambda k, t: 400+90*ease(k), gira=26.))
    # 1962
    a = I('July'); s = I('The Soviets'); p(a, selo(entra(ceu('ilha', 2.6, vel=1., z=1.0, z1=1.25, fx=.4, fx1=.6), 'dir'), 'JULY 1962', .1, tam=110, y=470), 'whoosh'); m(a, s)
    p(s, entra(sovietico(I('resumed')-s), Z), ('pop', I('resumed')-s))
    a = I('The U.S'); L = [('mesa', 1.6, .5, .42), ('equipe', .6, .5, .5), ('antena', 1.0, .52, .6), ('corrida', .3, .45, .6)]; T = [a, I('wants to'), I('what a'), I('blast this')]
    for i, ((c, ini, fx, f1), t) in enumerate(zip(L, T)): p(t, entra(ceu(c, ini, z=1.0, z1=1.18, fx=fx, fx1=f1, alt=1480, cy=760), ('esq', Z, 'cima', 'dir')[i]), 'pop')
    a = I('does to'); p(a, entra(faixas([('antena2', .4, '', 0, .5, 1.), ('antena', 1.3, 'RADAR', I('radar')-a, .6, 1.), ('sala', 1.2, 'RADIO', I('radio')-a, .45, 1.)]), 'cima', .6), ('pop', I('radar')-a), ('pop', I('radio')-a)); m(I('radar'), I('A Thor'))
    # o foguete
    a = I('A Thor'); p(a, entra(ceu('plataforma', .7, z=1.0, z1=1.25, fx=.60, fy=.5, alt=1600, cy=800), Z)); r = I('carries'); p(r, pancada(entra(ceu('fogo', 3.3, vel=1.2, z=1.0, z1=1.25, fx=.40, fx1=.44), FL), 0), ('impacto', 0))
    g = I('1.4'); u = I('about 250'); p(g-.02, bate(entra(ceu('sobe', 8.2, z=1.0, z1=1.2, fx=.5), Z), 0, [('1.4', 330, AMAR), ('MEGATONS', 200, OFF)], 1130), ('impacto_leve', 0)); m(g, I('Scientists')); p(u, subida(I('miles up')-u+.3, 0), ('contagem', .05), ('impacto_leve', I('miles up')-u+.3))
    # o que ficou
    a = I('Scientists'); j = I('Just not'); p(a, entra(terra(npart=lambda k, t: 60+90*k, R=185, gira=14.), 'cima'), 'whoosh'); p(j, bate(pancada(terra(t0=3.1, npart=lambda k, t: 150+2450*sai(t/.55), R=lambda k, t: 185+150*sai(t/1.), corp=(50, 150, 255), forca=1.25, gira=14.), 0), I('this much')-j, [('NOT THIS', 200, OFF), ('MUCH.', 260, AMAR)], 1180), ('impacto', 0)); m(j, I("NASA's report"))
    a = I("NASA's report"); c = I('considerably')-a; p(a, pagina('nasa_d1687_p1', 'NASA TECHNICAL NOTE D-1687', (932, 1000), (1400, 905), 1.5, [(1262, 866, 1640, 906), (140, 912, 385, 950)], c, .75, c-.1, (420, 915), I('than')-a-.1), ('papel', .05), ('impacto_leve', c)); 
    # sincronizada com um satélite
    a = I("NASA's own"); p(a, entra(encontro(I("approach")-a+.1, I('one')-a), 'dir'), 'whoosh', ('impacto', I('approach')-a+.1))
    a = I('Weeks'); p(a, entra(silencio(I('goes silent')+.35-a), Z)); m(I('goes silent')+.3, I('Several'))
    a = I('Several'); mo = I('But the'); v = I("hadn't"); p(a, entra(frota_([I('satellites are')-a+.2, I('damaged')-a+.3, mo-a+.45], v-a+.3), 'dir'), 'whoosh')
    # Telstar
    a = I('Telstar goes'); p(a, entra(lanca(I('one day')-a), 'cima'), 'zoom', ('pop', I('one day')-a))
    a = I('Its engineers'); p(a, entra(medida(I('Its command')-a+.5, I('hundred times')-a), Z), 'whoosh', ('impacto', I('hundred times')-a)); m(I('a hundred')-.05, I('Seven'))
    a = I('Seven'); f = I('is dead')-a; p(a, morte(I('Telstar is')-a-.15, f), ('contagem', 0), ('impacto', f)); m(I('Telstar is'), I('The bomb'))
    p(I('The bomb'), entra(ceu('raios', 7.5, z=1.35, z1=1.0, fx=.5, fy=.42), FL), 'whoosh')
    # o cancelamento
    a = I('Another'); c = I('gets')-a; p(a, carimbo(pancada(entra(cancelado(c), 'cima'), c+.12), c, 'CANCELED', 1080), ('carimbo', c+.1)); m(I('gets'), I('The official'))
    a = I('The official'); c = I('To avoid')-a; p(a, pagina('dominic_p236', 'OFFICIAL HISTORY, OPERATION DOMINIC I · P. 236', (932, 1300), (1265, 1962), 1.36, [(938, 1942, 1580, 1982)], c, 1.5, .85), ('papel', .05), ('impacto_leve', c))
    # anos
    a = I('The radiation'); p(a, entra(restam(I('for years')-a+.2), Z), ('contagem', .1)); m(I('for years'), I('And it'))
    a = I('And it'); p(a, rebobina(I('the moment')-a-.05), ('zoom', I('the moment')-a)); return P
