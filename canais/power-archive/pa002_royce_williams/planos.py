# lista de planos do Royce Williams (lido por montar.py). EVENTOS = sons. MUDO = trechos sem legenda (o letreiro já diz)
LEY, OSB = 'U.S. NAVY FILM · USS LEYTE · DEC 1950', 'U.S. NAVY FILM · JAN 1951'
BA, OKI, DV = 'F9F PANTHERS (BLUE ANGELS) · 1950', 'U.S. NAVY FILM · OKINAWA, 1945', 'VIDEO BY AUSTIN ROONEY, VIA DVIDS'
EVENTOS, MUDO = [], []

# ---------- desenhos ----------
MIG = np.array([[0, -50], [5, -44], [6, -22], [44, 14], [44, 22], [7, 6], [6, 28], [20, 42], [20, 48], [3, 42], [0, 50], [-3, 42], [-20, 48], [-20, 42], [-6, 28], [-7, 6], [-44, 22], [-44, 14], [-6, -22], [-5, -44]], np.float32)   # MiG-15 visto de cima
def silhueta(q, x, y, e, cor, op=1., ang=0., cheio=True, borda_=4):
    c, s = np.cos(ang), np.sin(ang); p = MIG*e; p = np.round(np.stack([x+p[:, 0]*c-p[:, 1]*s, y+p[:, 0]*s+p[:, 1]*c], 1)*16).astype(np.int32)[None]; cam = q.copy()
    if cheio: cv2.fillPoly(cam, p, cor, cv2.LINE_AA, 4)
    cv2.polylines(cam, p, True, cor, borda_, cv2.LINE_AA, 4); cv2.addWeighted(cam, op, q, 1-op, 0, q)
def escurece(pl, k=.4, desf=3):
    def d(q, t, D, n): pl(q, t, D, n); q[:] = (cv2.resize(cv2.GaussianBlur(cv2.resize(q, (W//6, H//6)), (0, 0), desf), (W, H))*k).astype(np.uint8)
    d.classe = pl.classe; return d
def tarjas(base, t2):
    """data com tarjas pretas deslizando: cartela nossa, não imita documento"""
    LN = [('18 NOV 1952', 0), ('KOREAN WAR', 1), ('F9F PANTHER', 2), ('MiG-15', 3)]
    def d(q, t, D, n):
        base(q, t, D, n); esc(q, 'ONE DAY. DECADES OF SILENCE.', W/2, 420, 46, VERDE, 'mono', sai(t/.25), sombra=.8)
        for s, i in LN:
            y = 570+i*160; esc(q, s, W/2, y, 124, op=sai((t-.04*i)/.15), sombra=.8); w = tx(s, 124).shape[1]+30; k = sai((t-t2-i*.16)/.17); cx(q, W/2-w/2, y-66, W/2-w/2+w*k, y+66, (8, 8, 8), 1)
            if 0 < k < 1: cx(q, W/2-w/2+w*k-8, y-66, W/2-w/2+w*k, y+66, VERM, 1)
    d.classe = 'graf'; return d
P7 = [(.50, .32), (.30, .41), (.70, .41), (.18, .53), (.82, .53), (.38, .56), (.62, .56)]
def sete(base, tm, some=None):
    """sete silhuetas aparecem uma a uma; em 'some' uma é atingida e sai da formação"""
    def d(q, t, D, n):
        base(q, t, D, n)
        for i, (x, y) in enumerate(P7):
            a = tm+i*.07; k = sai((t-a)/.12); X, Y, g, op, c = x*W+9*np.sin(t*2.1+i), y*H+8*np.cos(t*1.7+i)+60*(1-k), np.pi, k, OFF
            if some is not None and i == 0 and t > some: u = t-some; c = VERM; X += 700*u*u+60*u; Y -= 260*u*u+40*u; g += 2.4*u; op = k*(1-ease((u-.55)/.4))
            if k > 0: silhueta(q, X, Y, 1.75*(1+.05*t)*(1+.6*(1-k)), c, op, g)
            if some is not None and i == 0 and 0 <= t-some < .22: r = (t-some)/.22; cv2.circle(q, (int(x*W), int(y*H)), int(40+190*r), AMAR, int(16*(1-r))+1, cv2.LINE_AA)
        esc(q, 'ILLUSTRATION', 54, 345, 32, OFF, 'mono', .8, 'e', .8)
    d.classe = 'graf'; return d
@functools.lru_cache(None)
def chapa():
    """painel de avião azul-marinho com rebites, um pouco maior que a tela, e 263 furos sorteados sem encostar"""
    r = np.random.default_rng(263); w, h = 1500, 2500; y, x = np.mgrid[:h, :w].astype(np.float32); a = np.empty((h, w, 3), np.float32); a[:] = (74, 52, 38); a *= (.75+.5*np.exp(-((x-y*.35-250)/420)**2))[..., None]; a += cv2.GaussianBlur(r.normal(0, 60, (h, w)).astype(np.float32), (0, 0), 14, sigmaY=1)[..., None]*1.2
    for i in range(60): p = r.uniform(0, w), r.uniform(0, h); g = r.uniform(-.7, .7); L = r.uniform(30, 180); cv2.line(a, (int(p[0]), int(p[1])), (int(p[0]+L*np.cos(g)), int(p[1]+L*np.sin(g))), tuple(float(v) for v in np.float32((120, 104, 92))*r.uniform(.6, 1.1)), 1, cv2.LINE_AA)
    for X in range(110, w, 430): cv2.line(a, (X, 0), (X, h), (22, 16, 12), 5); cv2.line(a, (X+5, 0), (X+5, h), (112, 92, 76), 2)
    for X in range(110, w, 430):
        for Y in range(20, h, 46):
            for s in (-26, 32): cv2.circle(a, (X+s, Y), 6, (100, 82, 68), -1, cv2.LINE_AA); cv2.circle(a, (X+s+2, Y+2), 6, (34, 26, 20), 2, cv2.LINE_AA)
    for Y in range(240, h, 520): cv2.line(a, (0, Y), (w, Y), (22, 16, 12), 5); cv2.line(a, (0, Y+5), (w, Y+5), (112, 92, 76), 2)
    F = []
    while len(F) < 263:
        X, Y, R = r.uniform(235, w-235), r.uniform(330, h-330), float(np.clip(r.lognormal(2.35, .5), 6, 40))
        if all((X-u)**2+(Y-v)**2 > (R+s+13)**2 for u, v, s in F): F.append((X, Y, R))
    return np.clip(a, 0, 255), F, [r.uniform(.75, 1.3, 11) for _ in F]
def furos(tc, tt):
    """os 263 furos abrem um a um, com luz atravessando; conta de verdade o que está desenhado"""
    def d(q, t, D, n):
        a, F, J = chapa(); a = a.copy(); k = lin((t-tc)/(tt-tc)); N_ = int(round(263*k**1.5)); luz = np.zeros(a.shape[:2], np.float32)
        for (X, Y, R), j in list(zip(F, J))[:N_]:
            g = np.linspace(0, 2*np.pi, 12)[:-1]; p = np.stack([X+np.cos(g)*R*j, Y+np.sin(g)*R*j], 1); I = lambda s: np.round((np.float32((X, Y))+(p-(X, Y))*s)*16).astype(np.int32)[None]
            cv2.fillPoly(a, I(1.45), (150, 138, 128), cv2.LINE_AA, 4); cv2.fillPoly(a, I(1.2), (24, 18, 15), cv2.LINE_AA, 4); cv2.fillPoly(a, I(1.), (236, 246, 255), cv2.LINE_AA, 4); cv2.fillPoly(luz, I(1.), 1., cv2.LINE_AA, 4)
        s = cv2.resize(luz, (375, 625), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), 7)*1.3
        for m in range(1, 9): b += .16*(1-m/9)*cv2.warpAffine(s, np.float32([[1+m*.02, 0, -190*m*.02+m*3], [0, 1+m*.02, -240*m*.02+m*9]]), (375, 625))
        b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 1.5), (1500, 2500)); a = a*(.82-.1*k)+b[..., None]*np.float32((190, 215, 245))
        z = .98-.16*ease(t/D); e = max(z, W/1500); X0, Y0 = W/2-750*e+10*np.sin(t*1.3), H/2-1250*e; q[:] = np.clip(cv2.warpAffine(a, np.float32([[e, 0, X0], [0, e, Y0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)*vinh(W, H)*sombra()+grao(n//2 % 5), 0, 255).astype(np.uint8)
        g = 1+.18*np.exp(-max(0, t-tt)*7)*(t >= tt); w = 560; esc(q, str(N_), W/2, 1215, 250, AMAR if t >= tt else OFF, sombra=.9, esca=g)
        if t >= tt: esc(q, 'HOLES', W/2, 1420, 150, op=sai((t-tt)/.12), sombra=.95)
        tarja(q, 'ILLUSTRATION', 54, 345, 32)
    d.classe = 'graf'; return d
def anos(base, tf):
    """os anos correm de 1952 até passar de 50 anos de silêncio"""
    def d(q, t, D, n):
        base(q, t, D, n); k = ease(t/tf); A = 1952+51*k; cx(q, 120, 1010, W-120, 1016, LINHA, 1); cx(q, 120, 1006, 120+(W-240)*k, 1020, VERM, 1)
        for i in range(6): X = 120+(W-240)*i*10/51; cx(q, X-2, 990, X+2, 1036, OFF, .8); esc(q, str(1952+i*10), X, 1066, 30, OFF, 'mono', .75, sombra=.8)
        f = A % 1 if k < 1 else 0; y = 760
        esc(q, str(int(A)) if k < 1 else '50+', W/2, y-26*f, 330, AMAR if k >= 1 else OFF, op=1-.25*f, sombra=.95, esca=1+.14*np.exp(-max(0, t-tf)*8)*(t > tf)); esc(q, 'YEARS OF SILENCE' if k >= 1 else 'SILENT SINCE 1952', W/2, 540, 62, VERDE, 'mono', sombra=.9)
    d.classe = 'graf'; return d
@functools.lru_cache(None)
def mesa_():
    y, x = np.mgrid[:H, :W].astype(np.float32); a = np.empty((H, W, 3), np.float32); a[:] = (16, 20, 24); a += (150*np.exp(-(((x-540)/430)**2+((y-560)/520)**2)))[..., None]*np.float32((.38, .66, 1.)); jan = np.zeros((H, W), np.float32)
    for X in (290, 550):
        for Y in (250, 560): cv2.rectangle(jan, (X, Y), (X+240, Y+290), 1., -1)
    a += cv2.GaussianBlur(jan, (0, 0), 5)[..., None]*np.float32((60, 100, 128)); m = np.clip((y-1120)/30, 0, 1)[..., None]; t = np.float32((22, 30, 40))+(95*np.exp(-(((x-540)/470)**2+((y-1150)/190)**2)))[..., None]*np.float32((.4, .7, 1.)); a = a*(1-m)+t*m
    for X, s in ((330, 1), (750, -1)):     # duas xícaras em silhueta
        c = (12, 14, 16); cv2.ellipse(a, (X, 1235), (165, 34), 0, 0, 360, c, -1, cv2.LINE_AA); cv2.fillPoly(a, np.int32([[(X-112, 1010), (X+112, 1010), (X+84, 1200), (X+50, 1228), (X-50, 1228), (X-84, 1200)]]), c, cv2.LINE_AA); cv2.ellipse(a, (X-s*118, 1095), (52, 56), 0, 0, 360, c, 22, cv2.LINE_AA); cv2.ellipse(a, (X, 1010), (112, 20), 0, 0, 360, (52, 74, 96), -1, cv2.LINE_AA); cv2.ellipse(a, (X, 1012), (98, 14), 0, 0, 360, (18, 24, 32), -1, cv2.LINE_AA)
    return np.clip(a, 0, 255)
def mesa(tw):
    def d(q, t, D, n):
        a = mesa_().copy(); v = np.zeros((H//4, W//4), np.float32)
        for X in (330, 750):
            for j in range(34):
                u = (j/34+t*.35) % 1; cv2.circle(v, (int((X+(14+46*u)*np.sin(u*7+t*2.2+X))/4), int((995-520*u)/4)), int(5+14*u), float(.5*np.sin(np.pi*u)), -1)
        a += cv2.resize(cv2.GaussianBlur(v, (0, 0), 6), (W, H))[..., None]*np.float32((90, 112, 130)); e = 1.04+.12*t/D
        q[:] = np.clip(cv2.warpAffine(a, np.float32([[e, 0, W/2*(1-e)], [0, e, 1000*(1-e)]]), (W, H), borderMode=cv2.BORDER_REFLECT_101)*vinh(W, H)+grao(n//2 % 5), 0, 255).astype(np.uint8); esc(q, 'ILLUSTRATION', 54, 345, 32, OFF, 'mono', .8, 'e', .8)
    d.classe = 'graf'; return d
def fala(arq, ini, z=1.0, z1=1.12, fx=.5, nome=True, leg=DV):
    """Royce Williams de verdade, sem mexer em nada: só enquadramento"""
    def d(q, t, D, n):
        Q = clipe_(arq); im = Q[min(len(Q)-1, int((ini+t)*24000/1001))]; h, w = im.shape[:2]; e = H/h*(z+(z1-z)*t/max(D, .01)); X = float(np.clip(W/2-fx*w*e, W-w*e, 0)); Y = float(np.clip(H*.40-.40*h*e, H-h*e, 0)); p = cv2.warpAffine(im, np.float32([[e, 0, X], [0, e, Y]]), (W, H), flags=cv2.INTER_CUBIC); moldura(q, p, n, leg)
        if nome: k = sai(t/.2); w_ = tx('ROYCE WILLIAMS', 62).shape[1]+50; X0 = -w_+(w_+54)*k; cx(q, X0, 365, X0+w_, 470, VERM, .95); esc(q, 'ROYCE WILLIAMS', X0+25, 418, 62, al='e')
    d.classe = 'video'; return d
def citar(base, tm):
    LN = ['“...confirmation that', 'Soviet pilots', 'were involved...”']
    def d(q, t, D, n):
        base(q, t, D, n); k = sai(t/.22); Y0 = 560+240*(1-k); cx(q, 50, Y0-140, W-50, Y0+470, OFF, .96*k); cx(q, 50, Y0-140, 66, Y0+470, VERM, k); esc(q, 'SECRETARY OF THE NAVY, 2026', 96, Y0-78, 38, VERM, 'mono', k, 'e')
        for i, (s, tam) in enumerate(zip(LN, (78, 128, 88))):
            y = Y0+40+[0, 140, 280][i]; p = lin((t-tm)/.45) if i == 1 else 0
            if p > 0: cx(q, 90, y-68, 90+(tx(s, tam).shape[1]+6)*p, y+70, AMAR, .9)
            esc(q, s, 96, y, tam, GRAF, 'b' if i == 1 else 's', k, 'e')
        esc(q, 'Hall of Heroes induction, Pentagon', 96, Y0+425, 32, GRAF, 'mono', .8*k, 'e')
    d.classe = 'doc'; return d
def placar(base, t3, t4, tn, tq):
    """citação da medalha x filmes da Marinha: os dois números lado a lado, sem escolher um"""
    def d(q, t, D, n):
        base(q, t, D, n)
        for lado, (X, tit, sub, t0) in enumerate(((290, 'MEDAL OF HONOR', 'CITATION', 0), (790, "THE NAVY'S OWN", 'FILMS', tn))):
            k = sai((t-t0)/.2); o = k if lado == 0 or t >= tn else .25
            cx(q, X-228, 400, X+228, 1130, GRAF, .8*max(.3, k)); cx(q, X-228, 400, X+228, 409, VERM if lado == 0 else AMAR, max(.3, k)); esc(q, tit, X, 460, 42, VERDE, 'mono', max(.3, k)); esc(q, sub, X, 515, 42, VERDE, 'mono', max(.3, k))
            for i in range(4):
                x, y = X+(-95 if i % 2 == 0 else 95), 640+(i//2)*165; t_ = (t3+i*.16 if i < 3 else t4) if lado == 0 else tn+.35+i*.12; j = sai((t-t_)/.14); meia = lado == 0 and i == 3
                silhueta(q, x, y, 1.15, LINHA, .5, 0, False, 2)
                if t >= t_: silhueta(q, x, y, 1.15*(1+.5*(1-j)), (AMAR if meia else OFF), j*(.55+.35*np.sin(t*9) if meia else 1), 0, not meia)
            if lado == 0:
                if t >= t3+.32: esc(q, '3', X, 965, 200, op=sai((t-t3-.32)/.12)); esc(q, 'DESTROYED', X, 1062, 44, op=sai((t-t3-.32)/.12), fnt='mono') if t < t4 else esc(q, '+1 DAMAGED', X, 1075, 48, AMAR, 'mono')
            elif t >= tn+.8: esc(q, '4', X, 965, 200, AMAR, op=sai((t-tn-.8)/.12)); esc(q, 'DESTROYED', X, 1062, 44, fnt='mono')
        if t >= tq: r = lin((t-tq)/.14); e = 1+1.1*(1-r)**2; esc(q, 'DISPUTED', W/2, 800, 190, VERM, op=r, sombra=.95, esca=e)
    d.classe = 'graf'; return d
def volta(z0, z1, f0, f1):
    """último plano: abre da cabine até o enquadramento exato do primeiro quadro; o vídeo emenda sozinho"""
    def d(q, t, D, n):
        k = ease(t/D); i = int(round(8*(1-k))); acao_q(q, i, z0+(z1-z0)*k, (f0[0]+(f1[0]-f0[0])*k, f0[1]+(f1[1]-f0[1])*k), 9*(1-k), n)
    d.classe = 'ia'; return d
def acao_q(q, i, z, f, tr, n):
    im = ia_('abertura', i); e = z*1.03; dx, dy = tr*np.sin(n*1.9)+tr*.6*np.sin(n*3.1), tr*np.cos(n*2.3); X = np.clip(W/2-f[0]*W*e+dx, W-W*e, 0); Y = np.clip(H/2-f[1]*H*e+dy, H-H*e, 0)
    p = cv2.warpAffine(im, np.float32([[e, 0, X], [0, e, Y]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); p = (p-128)*1.08+128; g = p.mean(-1, keepdims=True); p = g+(p-g)*1.08; y = np.arange(H, dtype=np.float32); s = (1-.35*np.clip((y-1050)/400, 0, 1))[:, None, None]
    q[:] = np.clip(p*s*vinh(W, H)+grao(n//2 % 5)*.6, 0, 255).astype(np.uint8); esc(q, 'SIMULATION', 54, 345, 32, OFF, 'mono', .8, 'e', .8)

# ---------- a sequência ----------
def planos():
    I = em; P = []; Z, FL = 'zoom', 'flash'; d1, d2 = N['depoimento']['d1'], N['depoimento']['d2']
    def p(t, d, *sons):
        P.append((max(0, t-.04) if t > .1 else 0., d)); [EVENTOS.append((t+(s[1] if isinstance(s, tuple) else 0), s[0] if isinstance(s, tuple) else s)) for s in sons]
    A = lambda ini, *a, **k: acao('abertura', ini, *a, **k)
    # 0 a 3,8 s: o projétil acerta
    p(0, pancada(A(0, 1.12, 1.32, (.5, .45), (.45, .46), trem=(0, 8)), .42), ('impacto', .42))
    a = I('The hydraulics'); g = I('gone')-a; p(a, bate(pancada(entra(A(2.2, 1.9, 1.35, (.42, .46), (.5, .45), trem=8), Z), g), g, [('GONE.', 330, VERM)], 1270), 'whoosh', ('impacto_leve', g)); MUDO.append((a+g-.05, I('Much of')-.05))
    # o segredo
    a = I('Much of'); p(a, tarjas(escurece(filme('voo3', '', ini=.4, z=1.0, z1=1.3, cy=960), .34), I('classified')-a), 'whoosh', *[('carimbo', I('classified')-a+i*.16) for i in (0, 3)]);
    a = I('So how'); p(a, bate(entra(filme('voo1', BA, ini=2.0, vel=.9, z=1.25, z1=1.0, fx=.72, fx1=.62, cy=960), FL), I('what happened')-a, [('WHAT', 230, OFF), ('HAPPENED?', 190, AMAR)], 1180), 'zoom'); MUDO.append((I('what happened')-.05, I('November')-.05))
    # quem, onde
    a = I('November'); p(a, selo(entra(filme('estrela', LEY, ini=.5, z=1.05, z1=1.25, fx=.52, fx1=.6, cy=960), 'dir'), 'NOVEMBER 1952', .1), 'whoosh')
    a = I('The Korean'); p(a, bate(pancada(entra(filme('pouso2', LEY, ini=3.5, z=1.0, z1=1.12, fx=.5, cy=960), FL), I('Korean')-a), I('Korean')-a, [('KOREAN WAR', 170, VERM)], 1290), 'impacto_leve'); MUDO.append((I('Korean')-.05, I('Royce')-.05))
    a = I('Royce'); p(a, entra(fala('w1_seis', 6.05, 1.0, 1.1, .36), 'esq'), 'pop')
    a = I('flies an'); f = I('F9F')-a; p(a, bate(pancada(entra(filme('voo2', BA, ini=.9, z=1.0, z1=1.55, fx=.47, fx1=.5, cy=960), Z), f), f, [('F9F', 300, AMAR), ('PANTHER', 210, OFF)], 1150), 'whoosh', ('impacto_leve', f)); MUDO.append((a+f-.05, I('protecting')-.05))
    p(I('protecting'), entra(foto('frota', 'F9F OVER TASK FORCE 77 · AUG 1952', 1.05, 1.3, (.56, .5), (.50, .85), par=0), 'dir'), 'whoosh')
    # sete contra um
    a = I('Seven'); m = I('appear')-.05; p(a, bate(pancada(entra(foto('mig', 'MiG-15s · KOREA, APRIL 1951', 1.0, 1.35, (.40, .5), (.38, .42), par=0), FL), 0), 0, [('7 MiG-15s', 200, VERM)], 1290), 'impacto')
    p(m, bate(sete(escurece(foto('mig', '', 1.35, 1.45, (.38, .42), par=0), .5, 2), 0), -1, [('7 MiG-15s', 200, VERM)], 1290), ('contagem', 0)); MUDO.append((a-.05, I('By his')-.05))
    S7 = sete(escurece(foto('mig', '', 1.18, 1.3, (.55, .5), par=0), .5, 2), -2, I('hits one')-I('By his'))
    a = I('By his'); p(a, S7, ('impacto_leve', I('hits one')-a))
    S6 = sete(escurece(foto('mig', '', 1.3, 1.45, (.55, .5), par=0), .32, 2), -2, -2)
    f6 = d1[0]+(6.02-4.47); p(d1[0], selo(S6, 'VOICE: ROYCE WILLIAMS', 0., 418, tam=56)); p(f6+.04, fala('w1_seis', 6.02, 1.08, 1.2, .36));
    # o projétil e a volta
    a = I('Then comes'); p(a, pancada(entra(A(.1, 1.5, 1.9, (.42, .46), (.4, .47), trem=8), FL), .32), ('impacto', .32))
    p(I('Heading back'), entra(A(2.0, 1.0, 1.22, (.5, .45), trem=(8, 5)), 'dir'), 'whoosh')
    a = I('American ships', 2); p(a, selo(pancada(entra(filme('tiros', OKI, ini=.2, z=1.0, z1=1.3, fx=.5, cy=960), FL), I('fire on')-a), 'FRIENDLY FIRE', I('fire on')-a), 'impacto_leve')
    p(I('him by'), entra(filme('tracos', OKI, ini=1.0, z=1.15, z1=1.0, fx=.6, fx1=.5, cy=960), Z), 'zoom')
    # pousa; 263 furos
    a = I('He lands'); p(a, bate(pancada(entra(filme('pouso', LEY, ini=1.4, vel=1.4, z=1.0, z1=1.12, fx=.5, cy=960), 'cima'), I('lands')-a+.35), I('anyway')-a, [('ANYWAY.', 220, AMAR)], 1290), 'whoosh'); MUDO.append((I('anyway')-.05, I('The next')-.05))
    p(I('The next'), entra(filme('equipe', LEY, ini=1.5, z=1.0, z1=1.3, fx=.55, fx1=.45, cy=960), 'esq'), 'whoosh')
    a = I('finds'); u = I('holes')-a; p(a, pancada(furos(.05, u), u), ('contagem', .05), ('impacto', u)); MUDO.append((a-.05, I('Surviving')-.05))
    # a ordem
    a = I('Surviving'); p(a, bate(entra(filme('conves', LEY, ini=4.6, vel=.8, z=1.05, z1=1.35, fx=.42, fx1=.42, cy=960), Z), I('strangest')-a, [('THE STRANGEST', 150, OFF), ('PART', 190, AMAR)], 1210), 'zoom', ('impacto_leve', I('strangest')-a)); MUDO.append((I('strangest')-.05, I('An admiral')-.05))
    p(I('An admiral'), entra(filme('vultos', 'U.S. NAVY FILM · 1945', ini=8.5, z=1.0, z1=1.25, fx=.46, fx1=.44, cy=960), 'dir', .7)); p(d2[0], fala('w2_ordem', 3.27, 1.0, 1.1, .36))
    # o silêncio
    a = I('He stays'); p(a, entra(anos(escurece(filme('vultos', '', ini=9, z=1.2, z1=1.35, cy=960), .55, 3), I('fifty')-a+.2), Z, .6), ('contagem', .1), ('impacto_leve', I('fifty')-a+.2)); MUDO.append((I('more than')-.05, I('The first')-.05))
    a = I('The first'); w = I('his wife')-a; p(a, bate(mesa(w), w+.18, [('HIS WIFE.', 220, AMAR)], 1430), ('pop', w+.18)); MUDO.append((a+w-.05, I('In 2026')-.05))
    # o reconhecimento
    a = I('In 2026'); p(a, selo(entra(filme('voo3', BA, ini=3.2, vel=.9, z=1.0, z1=1.35, fx=.5, cy=960), FL), '2026', .1, tam=110), 'whoosh')
    a = I('cites'); p(a, entra(citar(escurece(filme('voo2', '', ini=1, z=1.1, z1=1.3, cy=960), .45), I('Soviet')-a), 'cima'), 'zoom', ('impacto_leve', I('Soviet')-a))
    a = I('His Medal'); b = I('Medal of')-a; p(a, bate(pancada(entra(filme('voo1', BA, ini=.9, vel=1., z=1.3, z1=1.0, fx=.72, fx1=.62, cy=960), FL), b), b, [('MEDAL', 270, AMAR), ('OF HONOR', 210, OFF)], 1170), 'whoosh', ('impacto_leve', b)); MUDO.append((a+b-.05, I('three MiGs')-.05))
    a = I('three MiGs')-.12; p(a, placar(escurece(filme('voo2', '', ini=.3, vel=.3, z=1.2, z1=1.5, cy=960), .4), I('three MiGs')-a, I('fourth')-a, I("The Navy's")-a, I('disputed')-a), 'whoosh', ('pop', I('three MiGs')-a), ('pop', I('fourth')-a), ('impacto_leve', I('disputed')-a)); MUDO.append((I('disputed')-.05, I('The fight')-.05))
    a = I('The fight'); p(a, bate(pancada(entra(filme('pouso', LEY, ini=7.4, z=1.0, z1=1.25, fx=.4, fx1=.45, cy=960), FL), I('on record')-a), I('on record')-a, [('ON RECORD.', 190, AMAR)], 1290), 'impacto_leve'); MUDO.append((I('on record')-.05, I('And he')-.05))
    p(I('And he'), entra(fala('w2_ordem', 8.32, 1.05, 1.0, .52, nome=False), 'esq', .7), 'whoosh')
    a = I('describe'); P.append((a-.04, volta(2.6, 1.12, (.72, .43), (.5, .45)))); return P
