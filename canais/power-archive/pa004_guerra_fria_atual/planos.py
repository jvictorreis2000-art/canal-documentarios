# lista de planos "quem conta as ogivas?" (lido por montar.py, depois de pa003/planos.py: usa a Terra, as páginas e o satélite de lá)
AF, AF26, NV = 'U.S. AIR FORCE FILM, 2017', 'FILE FOOTAGE: U.S. MISSILE TEST, NOV 2026', 'U.S. NAVY TEST LAUNCH FILM'; EVENTOS, MUDO = [], []
RUS, EUA, CHN = hx('#C8452F'), hx('#5FA8C8'), hx('#E0A92E'); MOS, WDC, PEQ = (55.7, 37.6), (38.9, -77.4), (39.9, 116.4); CAM = {'RUSSIA': (RUS, 'Russia'), 'U.S.': (EUA, 'United States of America'), 'CHINA': (CHN, 'China')}
DEST = (); mapa_base = mapa_
@functools.lru_cache(8)
def mapa_d(d):
    m = mapa_base().copy()
    for f in json.load(open(RAIZ+'/assets/mapas/ne_110m_admin_0_countries.geojson'))['features']:
        nm = f['properties'].get('ADMIN') or f['properties'].get('NAME')
        for k in d:
            if nm != CAM[k][1]: continue
            g = f['geometry']; G = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]; a = np.zeros(m.shape[:2], np.uint8)
            G = [p for p in G if not (k == 'RUSSIA' and 32 < min(v[0] for v in p[0]) < 33 and max(v[1] for v in p[0]) < 47)]      # Crimeia fica sem cor: território em disputa
            for p in G: q = np.float32(p[0]); cv2.fillPoly(a, [np.int32(np.stack([(q[:, 0]+180)/360*2048, (90-q[:, 1])/180*1024], 1))], 255)
            b = cv2.GaussianBlur(a, (0, 0), .8).astype(np.float32)[..., None]/255*.62; m = m*(1-b)+np.float32(CAM[k][0])*b
    return m
def mapa_(): return mapa_d(DEST) if DEST else mapa_base()
def globo(q, t, dest, **k):
    global DEST
    DEST = dest; espaco(q, t, **k); DEST = (); nota(q)
def vet(p): a, o = np.radians(p[0]), np.radians(p[1]); return np.float32((np.cos(a)*np.cos(o), np.cos(a)*np.sin(o), np.sin(a)))
def gc(a, b, s):
    """ponto na rota mais curta; devolve lat, lon"""
    A, B = vet(a), vet(b); w = np.arccos(np.clip(A@B, -1, 1)); p = (np.sin((1-s)*w)*A+np.sin(s*w)*B)/np.sin(w); return float(np.degrees(np.arcsin(p[2]))), float(np.degrees(np.arctan2(p[1], p[0])))
def ponto(q, x, y, c, r=13, pul=0.):
    brilho_(q, x, y, r*2.4, c, .8); cv2.circle(q, (int(x), int(y)), int(r), c, -1, cv2.LINE_AA); cv2.circle(q, (int(x), int(y)), int(r), OFF, 3, cv2.LINE_AA)
    if pul: cv2.circle(q, (int(x), int(y)), int(r+90*(pul % 1)), tuple(int(v*(1-pul % 1)) for v in c), 5, cv2.LINE_AA)
def aviao(q, x, y, ang, e=1.):
    """silhueta de avião de transporte vista de cima"""
    P = np.float32([(46, 0), (38, 6), (12, 7), (-6, 44), (-16, 44), (-8, 7), (-32, 6), (-42, 19), (-49, 19), (-44, 0)]); P = np.concatenate([P, P[::-1]*np.float32((1, -1))]); c, s = np.cos(ang), np.sin(ang); p = np.round((P*e@np.float32(((c, s), (-s, c)))+np.float32((x, y)))*16).astype(np.int32)[None]
    cv2.fillPoly(q, p+np.int32((90, 130)), (10, 8, 6), cv2.LINE_AA, 4); cv2.fillPoly(q, p, OFF, cv2.LINE_AA, 4)
def voo(a, b, nome, dest, cor_, dv=None, R=(190, 250), cy_=400):
    """o avião cruza o Ártico; a câmera acompanha e freia no destino"""
    def d(q, t, D, n):
        k = ease(t/((dv or D)*.92)); la, lo = gc(a, b, .25+.62*k); la0, lo0 = la-8, lo; r = R[0]+(R[1]-R[0])*k; globo(q, t, dest, la=la0, lo=lo0, R=r, cx_=270, cy_=cy_, luz=(-.3, .5, .8)); V = []
        for s in np.linspace(0, max(.02, k), 60): x, y, z = proj(*gc(a, b, s), 1+.10*np.sin(np.pi*s), la0, lo0, r, 270, cy_); V.append((x, y, z))
        for i in range(len(V)-1):
            if V[i][2] > .02 and i % 2 == 0: cv2.line(q, (int(V[i][0]), int(V[i][1])), (int(V[i+1][0]), int(V[i+1][1])), AMAR, 7, cv2.LINE_AA)
        for p, c in ((a, cor_[0]), (b, cor_[1])):
            x, y, z = proj(*p, 1, la0, lo0, r, 270, cy_)
            if z > .05: ponto(q, x, y, c, 12, t*1.6 if p == b else 0)
        p, o = V[-1], V[-4]; aviao(q, p[0], p[1], np.arctan2(p[1]-o[1], p[0]-o[0]), 1.9-.5*k); esc(q, nome, W/2, 470, 150, cor_[1], op=sai(t/.2), sombra=.95); ilus(q)
    d.classe = 'graf'; return d
def sim(ini, vel, nums=(), y=1290, **k):
    """a cena recriada; nums = (instante, texto) batendo na tela"""
    b = acao('abertura', ini, vel=vel, trem=4, **k)
    def d(q, t, D, n):
        b(q, t, D, n); L = [x for x in nums if t >= x[0]]
        if L: letrao(q, [(L[-1][1], 420, AMAR)], t-L[-1][0], y)
    d.classe = 'ia'; return d
def campo1550(tc, tn):
    """um ponto por ogiva: 1.550 de cada lado"""
    def d(q, t, D, n):
        q[:] = grade(); k = sai(t/tc); m = int(round(1550*k)); z = 15.2
        for j, (nm, c) in enumerate((('U.S.', EUA), ('RUSSIA', RUS))):
            X, Y = 54+j*506, 560; on = (t-tc)*1700-150; esc(q, nm, X+233, 490, 92, c, sombra=.9)
            i = np.arange(m); xs, ys = X+(i % 31)*z, Y+(i//31)*z*.86
            for x, y, i_ in zip(xs, ys, i): a = (i_ > m-60 and k < 1) or (t > tc and abs(x+y-600-on) < 55); cv2.rectangle(q, (int(x), int(y)), (int(x+9), int(y+8)), OFF if a else c, -1)
        nota(q); esc(q, 'ONE SQUARE = ONE DEPLOYED WARHEAD', W/2, SY, 34, OFF, 'mono', .9, sombra=.9); esc(q, f'{m:,}' if t < tn else '1,550', W/2, 1325, 250, AMAR, sombra=.95, esca=1+.15*np.exp(-max(0, t-tc)*9)*(t > tc)); esc(q, 'WARHEADS EACH', W/2, 1535, 110, sombra=.95, op=sai((t-tn)/.15)); ilus(q)
    d.classe = 'graf'; return d
BASES = [(47.5, -111.2), (48.4, -101.4), (41.1, -104.9), (32.5, -93.7), (38.7, -93.5), (30.8, -81.5), (47.7, -122.7)]
def qual(tl, te):
    """o avião pousa; só então uma base é escolhida"""
    def d(q, t, D, n):
        k = ease(t/tl); R = 330+40*t/D; la0, lo0 = 41, -97; globo(q, t, ('U.S.',), la=la0, lo=lo0, R=R, cx_=270, cy_=400, luz=(-.3, .5, .8)); pr = lambda p: proj(*p, 1, la0, lo0, R, 270, 400); xe, ye, _ = pr(WDC)
        for i, b in enumerate(BASES):
            x, y, _ = pr(b); es = i == 2 and t > te
            if es: cv2.line(q, (int(xe), int(ye)), (int(xe+(x-xe)*sai((t-te)/.2)), int(ye+(y-ye)*sai((t-te)/.2))), AMAR, 9, cv2.LINE_AA)
            ponto(q, x, y, AMAR if es else (150, 150, 145), 24 if es else 17, (t-te)*2 if es else 0)
            if t < te: esc(q, '?', x, y-66-8*np.sin(t*7+i), 92, OFF, sombra=.95, op=sai((t-.1-i*.09)/.15))
        xi, yi = 1240, 60; x, y = xi+(xe-xi)*k, yi+(ye-yi)*k; ponto(q, xe, ye, EUA, 15, t*1.5); aviao(q, x, y, np.arctan2(ye-yi, xe-xi), 2.5-1.1*k)
        if t > te: x, y, _ = pr(BASES[2]); esc(q, 'THIS ONE', x+20, y-100, 110, AMAR, op=sai((t-te)/.12), sombra=.95, esca=1+.5*np.exp(-(t-te)*14))
        ilus(q)
    d.classe = 'graf'; return d
@functools.lru_cache(4)
def cone_(pano, seed=1):
    """cone liso de metal (0) ou com pano amarrado (1): imagem e máscara"""
    w, h = 340, 720; y, x = np.mgrid[:h, :w].astype(np.float32); v = np.clip((y-14)/(h-40), 0, 1); r = (26+118*v**.86)*(1.10 if pano else 1.); r = np.where(y < 14+26, np.sqrt(np.clip(26**2-(40-y)**2, 0, None))*(1.10 if pano else 1), r)
    if pano: r = r+5*np.sin(y/46+1)*v+np.where(y > h-120, 15*np.clip((y-h+120)/90, 0, 1)-11*np.exp(-((y-h+120)/12)**2), 0)
    nx = np.clip((x-w/2)/np.maximum(r, 1), -1, 1); m = np.clip(r-np.abs(x-w/2), 0, 1)*(y > 14)*np.clip(h-18-y+14*np.sqrt(1-nx*nx), 0, 1); a = np.arcsin(nx)
    if pano: f = .11*np.sin(a*7+v*3+seed)+.08*np.sin(a*13-v*5+2*seed); a2 = a+f*v*2.4; l = .06+.62*np.clip(np.cos(a2+.65), 0, 1)+.16*np.clip(np.cos(a2-1.2), 0, 1); l *= 1-.5*np.exp(-((y-h+121)/5)**2); c = np.float32((72, 92, 84))
    else: l = .08+.55*np.clip(np.cos(a+.65), 0, 1)**1.4+.9*np.clip(np.cos(a+.7), 0, 1)**40+.25*np.clip(np.cos(a-1.15), 0, 1)**6; l = l*(1-.35*(np.abs(v-.62) < .006)-.35*(np.abs(v-.9) < .006)); c = np.float32((226, 222, 214))
    return np.clip(l[..., None]*c*1.5, 0, 255), m
def ogivas(tc, tn):
    """desenho: o pano cai sobre cada cone, e mesmo assim dá para contar"""
    def d(q, t, D, n):
        y = np.arange(H, dtype=np.float32)[:, None, None]; q[:] = np.clip(np.float32((26, 24, 20))*(.5+1.5*np.exp(-((y-820)/420)**2)), 0, 255).astype(np.uint8); z = 1+.06*t/D; cv2.ellipse(q, (W//2, 1120), (int(640*z), 130), 0, 0, 360, (58, 56, 52), -1, cv2.LINE_AA); cv2.ellipse(q, (W//2, 1108), (int(640*z), 126), 0, 0, 360, (84, 82, 77), -1, cv2.LINE_AA)
        for i in (0, 2, 1):
            x0, y0 = int(W/2+(i-1)*325*z-170), 440+(46 if i == 1 else 0); k = ease((t-tc-i*.14)/.32); g, gm = cone_(0); p, pm = cone_(1, i+1); hh_ = g.shape[0]; yy = np.arange(hh_, dtype=np.float32)[:, None]; mk = pm*np.clip((k*(hh_+30)-yy)/12, 0, 1); dy = int(-60*(1-k)*(k > 0)); u0, u1 = max(0, x0), min(W, x0+340); sl = slice(u0-x0, u1-x0)
            cv2.ellipse(q, (x0+170, y0+700), (165, 30), 0, 0, 360, (40, 39, 36), -1, cv2.LINE_AA)
            for im, m, o in ((g, gm*(1-mk), 0), (p, mk, dy)): s = q[y0+o:y0+o+hh_, u0:u1]; s[:] = (s*(1-m[:, sl, None])+im[:, sl]*m[:, sl, None]).astype(np.uint8)
            o = t-tn-i*.17
            if o > 0: esc(q, str(i+1), x0+170, y0+470, 210, AMAR, op=sai(o/.1), sombra=.95, esca=1+1.0*np.exp(-o*14))
        q[:] = np.clip(q.astype(np.float32)*vinh(W, H)+grao(n//2 % 5)*.5, 0, 255).astype(np.uint8); ilus(q)
    d.classe = 'graf'; return d
def rotas(tp):
    """visitas indo e vindo até pararem no ar"""
    def d(q, t, D, n):
        la0, lo0, R = 62, -25+4*t, 225+12*t; globo(q, t, ('U.S.', 'RUSSIA'), la=la0, lo=lo0, R=R, cx_=270, cy_=420, luz=(-.3, .5, .8)); a = max(0, t-tp); u = min(t, tp)
        for j in range(4):
            A, B = (MOS, WDC) if j % 2 else (WDC, MOS); s = .08+.84*((u*.3+[.1, .2, .6, .7][j]) % 1); x, y, z = proj(*gc(A, B, s), 1.02+.42*(j % 2)*np.sin(np.pi*s), la0, lo0, R, 270, 420); x2, y2, _ = proj(*gc(A, B, min(1, s+.02)), 1.02+.42*(j % 2)*np.sin(np.pi*min(1, s+.02)), la0, lo0, R, 270, 420); u_ = np.float32((x2-x, y2-y)); u_ /= np.linalg.norm(u_)+1e-6; x, y = x-u_[1]*62, y+u_[0]*62; aviao(q, x, y, np.arctan2(u_[1], u_[0]), 1.5)
            if a: cv2.line(q, (int(x-40), int(y-40)), (int(x+40), int(y+40)), VERM, int(12*sai(a/.1))+1, cv2.LINE_AA); cv2.line(q, (int(x+40), int(y-40)), (int(x-40), int(y+40)), VERM, int(12*sai(a/.1))+1, cv2.LINE_AA)
        for p, c in ((MOS, RUS), (WDC, EUA)): x, y, z = proj(*p, 1, la0, lo0, R, 270, 420); ponto(q, x, y, c, 14)
        if a: q[:] = np.clip(q*(1-.35*sai(a/.3)), 0, 255).astype(np.uint8)
        ilus(q)
    d.classe = 'graf'; return d
def dados(t1, t2, vista, txt):
    """blocos de dados passam nos dois sentidos; em t1 os russos param, em t2 os americanos rareiam"""
    def d(q, t, D, n):
        la0, lo0, R, cy_ = vista; lo0 = lo0+5*t; globo(q, t, ('U.S.', 'RUSSIA'), la=la0, lo=lo0, R=R, cx_=270, cy_=cy_, luz=(-.3, .5, .8)); r = np.random.default_rng(8)
        for sent in (0, 1):
            A, B, c = (MOS, WDC, RUS) if sent == 0 else (WDC, MOS, EUA); tt = t1 if sent == 0 else t2
            for j in range(15):
                v = r.uniform(0, 1); s = (min(t, tt if sent == 0 else 99)*.55+j/15) % 1; a = max(0, t-tt); op = 1.
                if a > 0: op = max(0, 1-a*2.2) if sent == 0 else (1. if j % 3 == 0 else max(0, 1-a*2.2))
                if op <= 0: continue
                x, y, z = proj(*gc(A, B, s), 1.02+(.40 if sent else .03)*np.sin(np.pi*s), la0, lo0, R, 270, cy_); dx_ = proj(*gc(A, B, min(1, s+.02)), 1.02+(.40 if sent else .03)*np.sin(np.pi*min(1, s+.02)), la0, lo0, R, 270, cy_); u_ = np.float32((dx_[0]-x, dx_[1]-y)); u_ /= np.linalg.norm(u_)+1e-6; x, y = x-u_[1]*30, y+u_[0]*30; cai = 500*a*a*(.5+v) if (a > 0 and (sent == 0 or j % 3)) else 0
                brilho_(q, x, y+cai, 22, c, .35*op); cx(q, x-17, y-12+cai, x+17, y+12+cai, tuple(int(.35*w+.65*255) for w in c), op)
        for p, c, nm, dy in ((MOS, RUS, 'RUSSIA', -80), (WDC, EUA, 'U.S.', 84)): x, y, z = proj(*p, 1, la0, lo0, R, 270, cy_); ponto(q, x, y, c, 16); esc(q, nm, np.clip(x, 190, W-210), y+dy, 84, c if nm == 'U.S.' else (110, 130, 240), sombra=.95)
        esc(q, txt, W/2, SY, 34, OFF, 'mono', .95, sombra=.9); ilus(q)
    d.classe = 'graf'; return d
def apoio(ta):
    """duas placas: a russa só fica de pé enquanto a americana encostar nela"""
    def d(q, t, D, n):
        q[:] = grade(); nota(q); z = 1+.05*t/D; chao = 1120; cx(q, 0, chao, W, chao+5, LINHA, 1); k = ease((t-ta)/.35); sol = np.exp(-max(0, t-ta-.35)*7)*np.sin(max(0, t-ta-.35)*40)*.03 if t > ta+.35 else 0; cai = .10*np.sin(t*5)*(1-k) if t < ta+.35 else 0
        for nm, c, pe, ang, x0 in (('RUSSIA', RUS, 210, .30+cai+sol, 0), ('U.S.', EUA, 870, -.30-sol, (1-k)*700)):
            L, e = 590*z, 86; u = np.float32((np.sin(ang), -np.cos(ang))); v = np.float32((np.cos(ang), np.sin(ang))); p0 = np.float32((pe+x0, chao)); P = np.float32([p0-v*e/2, p0+v*e/2, p0+v*e/2+u*L, p0-v*e/2+u*L]); S_ = P+np.float32((26, 0)); cv2.fillPoly(q, [np.int32(S_)], tuple(int(w*.35) for w in c), cv2.LINE_AA); cv2.fillPoly(q, [np.int32(P)], c, cv2.LINE_AA)
            m = p0+u*L*.5; a = tx(nm, 84); g = np.degrees(-ang)+(90 if ang > 0 else -90); h_, w_ = a.shape; o = int(np.hypot(h_, w_))+4; M_ = cv2.getRotationMatrix2D((w_/2, h_/2), g, 1)+np.float32([[0, 0, o/2-w_/2], [0, 0, o/2-h_/2]]); mist(q, cv2.warpAffine(a, M_, (o, o)), m[0]-o/2, m[1]-o/2, OFF)
        esc(q, 'OLD LIMITS', W/2, 395, 84, OFF, sombra=.9); esc(q, 'RUSSIAN STATEMENT, FEB 11, 2026', W/2, SY, 34, OFF, 'mono', .95, sombra=.9); ilus(q)
    d.classe = 'graf'; return d
def selo_est(q, a): k = sai(a/.15); w = tx('ESTIMATE, 2026', 84).shape[1]+50; X = W/2-w/2-700*(1-k); cx(q, X, 1555, X+w, 1685, VERM, .95); esc(q, 'ESTIMATE, 2026', X+w/2, 1620, 84, OFF)
def china(tp, tf):
    """mergulho até a China; 620 pontos, um por ogiva"""
    def d(q, t, D, n):
        k = ease(t/tp); R = 175+95*k; globo(q, t, ('CHINA',), la=20+14*k, lo=40+64*k, R=R, cx_=270, cy_=400-60*sai((t-tp)/.3), brilho=1-.45*lin((t-tp)/.3), luz=(-.3, .5, .8))
        if t < tp: esc(q, 'CHINA', W/2, 470, 190, CHN, op=sai((t-.1)/.15), sombra=.95)
        else:
            a = t-tp; m = int(round(620*sai(a/(tf-tp)))); z = 30.; i = np.arange(m)
            on = (t-tf)*1500-200
            for x, y, j in zip(90+(i % 31)*z, 500+(i//31)*z, i): g = float(np.exp(-((x+y-590-on % 2100)/150)**2)) if t > tf else 0; cx(q, x-2*g, y-9*g, x+19+3*g, y+19-6*g, OFF if j > m-25 and m < 620 else tuple(int(c+(o-c)*g) for c, o in zip(CHN, OFF)), .95)
            esc(q, f'~{m}', W/2, 1290, 290, AMAR, sombra=.95, esca=1+.15*np.exp(-max(0, t-tf)*9)*(t > tf)); esc(q, 'WARHEADS', W/2, 1480, 100, sombra=.95); t > tf+.1 and selo_est(q, t-tf-.1); esc(q, 'ONE SQUARE = ONE WARHEAD, DEPLOYED OR NOT', W/2, 440, 34, OFF, 'mono', .9, sombra=.9)
        ilus(q)
    d.classe = 'graf'; return d
def fora(tn):
    def d(q, t, D, n):
        q[:] = grade(); nota(q); k = sai(t/.35); cv2.ellipse(q, (W//2, 680), (470, 235), 0, -90, -90+360*k, AMAR, 11, cv2.LINE_AA); esc(q, 'NEW START', W/2, 400, 84, AMAR, op=k, sombra=.9); esc(q, 'U.S.', 275, 680, 120, EUA, sombra=.9); esc(q, 'RUSSIA', 690, 680, 120, (110, 130, 240), sombra=.9)
        j = ease((t-tn)/.25); x = W/2; y = 1060+46*j+6*np.sin(t*5); esc(q, 'CHINA', x, y, 190, CHN, sombra=.95, esca=1+.06*np.exp(-max(0, t-tn)*10)*(t > tn)); ilus(q)
    d.classe = 'graf'; return d
def mesa_(ts, tp):
    """mesa vista de cima, três placas de nome"""
    def d(q, t, D, n):
        q[:] = np.clip(grade().astype(np.float32)*.9, 0, 255).astype(np.uint8); z = 1+.06*t/D; cy0 = 800; cv2.ellipse(q, (W//2+14, cy0+26), (int(430*z), int(330*z)), 0, 0, 360, (8, 8, 8), -1, cv2.LINE_AA); cv2.ellipse(q, (W//2, cy0), (int(430*z), int(330*z)), 0, 0, 360, (38, 58, 92), -1, cv2.LINE_AA); cv2.ellipse(q, (W//2, cy0), (int(395*z), int(300*z)), 0, 0, 360, (52, 78, 120), -1, cv2.LINE_AA); nota(q)
        for (nm, c, x, y), t0 in zip((('TRUMP', EUA, 250, 640), ('XI', CHN, 540, 1040), ('PUTIN', RUS, 830, 640)), ts):
            o = t-t0
            if o > 0: e = 1+.8*np.exp(-o*16); w = tx(nm, 92).shape[1]+44; cx(q, x-w/2*e+8, y-62*e+10, x+w/2*e+8, y+62*e+10, (0, 0, 0), .5); cx(q, x-w/2*e, y-62*e, x+w/2*e, y+62*e, OFF, sai(o/.1)); cx(q, x-w/2*e, y+46*e, x+w/2*e, y+62*e, c, sai(o/.1)); esc(q, nm, x, y-8, 92, GRAF, op=sai(o/.1), esca=e)
        if t > tp: esc(q, 'TALKS', W/2, cy0+10, 120, AMAR, op=sai((t-tp)/.12), sombra=.95, esca=1+.5*np.exp(-(t-tp)*13))
        ilus(q)
    d.classe = 'graf'; return d
def lugar():
    def d(q, t, D, n):
        k = ease(t/(D*.8)); la0, lo0, R = 20+4*k, 70+42*k, 190+190*k; globo(q, t, ('CHINA',), la=la0, lo=lo0, R=R, cx_=270, cy_=420, luz=(-.3, .5, .8)); x, y, z = proj(22.5, 114, 1, la0, lo0, R, 270, 420); ponto(q, x, y, VERM, 18, t*1.8); esc(q, 'SHENZHEN', x, y-95, 110, OFF, op=sai((t-.35)/.15), sombra=.95); ilus(q)
    d.classe = 'graf'; return d
def folha_(tn):
    """papel nosso, com a linha do limite em branco"""
    def d(q, t, D, n):
        q[:] = grade(); nota(q); k = sai(t/.28); y0 = 430+700*(1-k); cx(q, 148, y0+14, 952, y0+674, (0, 0, 0), .5); cx(q, 138, y0, 942, y0+660, OFF, 1); esc(q, 'SHENZHEN, NOV 19, 2026', 540, y0+80, 46, GRAF, 'mono')
        for i, w in enumerate((640, 560, 610)): cx(q, 220, y0+160+i*44, 220+w, y0+172+i*44, (170, 175, 176), 1)
        esc(q, 'NEW LIMIT:', 220, y0+365, 100, GRAF, al='e'); cx(q, 220, y0+560, 860, y0+566, GRAF, 1)
        if t < tn: cx(q, 226, y0+470, 234, y0+548, GRAF, float(np.sin(t*16) > 0))
        else: esc(q, 'NONE', 540, y0+492, 128, VERM, op=sai((t-tn)/.1), esca=1+1.0*np.exp(-(t-tn)*14))
        ilus(q)
    d.classe = 'graf'; return d
def orbita(D0):
    def d(q, t, D, n):
        k = t/D; globo(q, t, ('U.S.',), la=30+6*k, lo=-118+14*k, R=300+60*k, cx_=270, cy_=640, luz=(-.3, .6, .7)); x, y = 300+330*k, 560-60*np.sin(k*3); gx, gy, _ = proj(41.1, -104.9, 1, 30+6*k, -118+14*k, 300+60*k, 270, 640)
        f = q.copy(); cv2.fillPoly(f, [np.int32([(x, y+70), (gx-95, gy), (gx+95, gy)])], AMAR, cv2.LINE_AA); cv2.addWeighted(f, .28+.08*np.sin(t*18), q, .72-.08*np.sin(t*18), 0, q); tambor(q, x, y, 1.45, t, 1., 1, .15); ilus(q)
    d.classe = 'graf'; return d
def mira(pl, t0, txt):
    """colchetes de mira que fecham no alvo"""
    def d(q, t, D, n):
        pl(q, t, D, n); k = sai((t-t0)/.22)
        if t < t0: return
        a = 620-270*k; X, Y = 540, 760
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): p = (int(X+sx*a), int(Y+sy*a)); cv2.line(q, p, (int(p[0]-sx*110), p[1]), AMAR, 12, cv2.LINE_AA); cv2.line(q, p, (p[0], int(p[1]-sy*110)), AMAR, 12, cv2.LINE_AA)
        esc(q, txt, X, Y+a+75, 92, AMAR, op=k, sombra=.95)
    d.classe = pl.classe; return d
def planos():
    I = em; P = []; Z, FL = 'zoom', 'flash'
    def p(t, d, *sons): P.append((max(0, t-.04) if t > .1 else 0., d)); [EVENTOS.append((t+(s[1] if isinstance(s, tuple) else 0), s[0] if isinstance(s, tuple) else s)) for s in sons]
    m = lambda a, b: MUDO.append((a-.05, b-.05)); F = lambda c, ini, cr=AF, **k: filme(c, cr, ini=ini, **k)
    # abertura
    a = I('land in'); p(0, bate(pancada(sim(0, 1.25, z=1.0, z1=1.18, f0=(.5, .36)), 0, f=1.2), .03, [('RUSSIAN', 225, AMAR), ('INSPECTORS', 190, OFF)], 1230, a-.08), ('impacto', 0)); m(0, a)
    p(a, entra(voo(MOS, WDC, 'AMERICA', ('U.S.', 'RUSSIA'), (RUS, EUA)), 'dir'), 'whoosh')
    a = I('pick a'); p(a, entra(F('topo', .3, z=1.0, z1=1.25, fx=.5), Z), ('pop', 0))
    a = I('and count'); b = I('Americans'); w = I('warheads'); p(a, sim(2.5, 1.55, ((I('count the')-a, '1'), (w-a-.02, '2'), (w-a+.34, '3')), 1330), ('impacto_leve', I('count the')-a), ('impacto_leve', w-a), ('impacto', w-a+.34)); m(I('count the'), b)
    p(b, entra(voo(WDC, MOS, 'RUSSIA', ('U.S.', 'RUSSIA'), (EUA, (110, 130, 240))), 'esq'), 'whoosh')
    # o acordo
    a = I('The deal'); n_ = I('New START'); l = I('The limit'); p(a, bate(entra(foto('praga', 'WHITE HOUSE PHOTO, PRAGUE, 2010', 1.0, 1.06, (.17, .4), (.72, .4), alt=1480, cy=770), Z), n_-a, [('NEW START', 200, AMAR)], 1290), 'zoom', ('impacto', n_-a)); m(n_, l)
    p(l, entra(campo1550(I('deployed')-l, I('deployed')-l), 'cima'), ('contagem', .1), ('impacto_leve', I('deployed')-l)); m(l, I('The rules'))
    # as regras
    a = I('The rules'); b = I('But the'); h = I("32 hours'")-a; p(a, pagina('p-078', 'NEW START PROTOCOL, 2010 · P. 78', (850, 1000), (1265, 900), 1.45, [(1249, 866, 1552, 909)], h, .45, h-.35), ('papel', .05), ('impacto_leve', h))
    la = I('landed'); p(b, entra(qual(la-b, la-b+.12), Z), 'whoosh', ('impacto', la-b+.12)); a = I('The hosts'); m(la+.1, a)
    c = I('every'); p(a, pagina('p-095', 'NEW START PROTOCOL, 2010 · P. 95', (850, 1400), (1225, 1665), 1.6, [(1290, 1614, 1552, 1657), (1118, 1672, 1440, 1715)], I('could cover')-a-.45, .33, .5), ('papel', .05)); h = I('hide the'); p(c, entra(ogivas(.32, h-c), Z), ('pop', .35), ('impacto', h-c)); 
    # a contagem para
    a = I('Then 2020'); y = I('2020'); e = I('The pandemic'); s = I('stops the'); p(a, bate(pancada(entra(rotas(s-a), Z), s-a), y-a, [('2020', 420, AMAR)], 1180, e-a-.02), ('impacto', y-a), ('impacto', s-a)); m(a, e+.06)
    a = I('They never'); p(a, F('vazio', .9, z=1.0, z1=1.12, fx=.62, fx1=.45, alt=1500, cy=760), 'whoosh')
    a = I('In 2023'); s = I('suspends'); b = I('Washington'); p(a, bate(pancada(entra(dados(s-a, 99, (64, -28, 225, 420), 'TREATY DATA EXCHANGE'), Z), s-a), s-a, [('SUSPENDED', 220, VERM)], 1290, I("Russia's part")-a+.35), ('impacto', s-a)); m(s, I("Russia's part")+.35)
    h = I('holding')-b; p(b, entra(dados(-9, h, (52, -50, 275, 440), 'TREATY DATA EXCHANGE, JUNE 2023'), 'dir'), 'zoom', ('pop', h))
    a = I('And on'); f = I('February'); r_ = I('runs out'); p(a, selo(entra(F('tampa', 3.2, AF26, vel=1.15, z=1.0, z1=1.2, fx=.44, fy=.55), 'cima'), 'FEB 5, 2026', f-a, tam=118, y=470), 'whoosh', ('pop', f-a)); d_ = I('Days later'); p(r_, bate(pancada(F('tampa', 10.35, AF26, vel=.75, z=1.15, z1=1.3, fx=.44, fy=.5), 0, f=1.5), .12, [('EXPIRED', 290, VERM)], 1260), ('impacto', 0)); m(r_, d_)
    # hoje
    ta = I('as long')-d_; p(d_, pancada(entra(apoio(ta), Z), ta+.33), 'whoosh', ('impacto_leve', ta+.3)); a = I('Nobody goes'); p(a, entra(F('escuro', 1.5, z=1.0, z1=1.25, fx=.5), Z), 'zoom')
    a = I('And China'); u = I('About'); n_ = I('It was'); p(a, entra(china(u-a, I('warheads by')-a), Z), 'whoosh', ('contagem', u-a), ('impacto_leve', I('warheads by')-a)); m(a, n_)
    p(n_, entra(fora(I('never in')-n_), 'cima'), ('impacto_leve', I('never in')-n_))
    a = I('In November'); p(a, selo(entra(lugar(), Z), 'NOV 19, 2026', .15, tam=110, y=480), 'whoosh'); a = I('Trump'); p(a, entra(mesa_([.02, I('Xi')-a, I('Putin promise')-a], I('talks on')-a), 'cima'), ('pop', 0), ('pop', I('Xi')-a), ('pop', I('Putin promise')-a), ('impacto_leve', I('talks on')-a))
    a = I('They announce'); p(a, entra(folha_(I('no new')-a), 'cima'), ('papel', 0), ('impacto', I('no new')-a))
    a = I('Satellites'); s = I('a missile'); p(a, entra(orbita(s-a), 'dir'), 'whoosh'); p(s, mira(entra(F('silo', 3.0, z=1.0, z1=1.12, fx=.55, alt=1700, cy=780), Z), .12, 'MISSILE SILO'), ('pop', .12)); a = I("They can't"); m(s, a)
    w = I('warheads are'); p(a, entra(F('ponta', .2, z=1.0, z1=1.15, fx=.57, alt=1700, cy=800), 'cima')); h = I('how many'); b = I("So who's"); p(h, bate(entra(foto('ogiva', 'U.S. AIR FORCE PHOTO', 1.0, 1.2, (.42, .55), (.40, .60), alt=1750, cy=820), Z), 0, [('HOW MANY?', 210, AMAR)], 1290), ('impacto', 0)); m(h, b)
    c = I('counting now'); p(b, bate(pancada(entra(F('noite', 4.7, 'FILE FOOTAGE: U.S. MISSILE TEST', z=1.0, z1=1.15, fx=.47, fy=.5), FL), 0), c-b, [("WHO'S", 220, OFF), ('COUNTING?', 210, AMAR)], 1170), ('impacto', 0), ('impacto', c-b)); n_ = I('Nobody from'); m(c, n_)
    p(n_, entra(F('trident', 0., NV, vel=1., z=1.0, z1=1.1, fx=.46, fx1=.36), FL), 'zoom')
    a = I('even though'); D_ = DUR-a+.04; p(a, entra(sim(2.3, -2.3/D_, z=1.0, z1=1.0, f0=(.5, .36)), Z, saida=False), ('zoom', 0)); return P
