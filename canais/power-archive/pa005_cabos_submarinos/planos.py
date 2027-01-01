# lista de planos "o bilhete e a âncora" (lido por montar.py depois de pa003 e pa004: usa páginas, globo, cenas e letreiros de lá)
NV, NB, EX = 'FILE FOOTAGE: U.S. NAVY, 2026', 'FILE FOOTAGE: NATO, FEB 2025', 'U.S. ARMY DIVERS, HAWAII, 2019'; DS = 'STATE DEPARTMENT BULLETIN, 1959'; EVENTOS, MUDO = [], []
CAM['FINLAND'] = (hx('#5FA8C8'), 'Finland'); MAR = hx('#163A46'); AREIA = hx('#8A7A58'); FERRO = hx('#A8562E')
def cena(arq, ini, vel, nums=(), y=1290, trem=4, **k):
    b = acao(arq, ini, vel=vel, trem=trem, **k)
    def d(q, t, D, n):
        b(q, t, D, n); L = [x for x in nums if t >= x[0]]
        if L: letrao(q, L[-1][1], t-L[-1][0], y)
    d.classe = 'ia'; return d
@functools.lru_cache(2)
def mar_():
    """fundo de carta náutica"""
    y, x = np.mgrid[:H, :W].astype(np.float32); q = np.empty((H, W, 3), np.float32); q[:] = MAR; q *= (.55+.6*np.exp(-(((x/W-.5)/.7)**2+((y/H-.4)/.38)**2)))[..., None]
    r = np.random.default_rng(3); z = cv2.GaussianBlur(r.normal(0, 1, (H//8, W//8)).astype(np.float32), (0, 0), 9); z = cv2.resize(z/np.abs(z).max(), (W, H), interpolation=cv2.INTER_CUBIC)
    for l in np.linspace(-.6, .6, 9): q += (np.exp(-((z-l)/.012)**2)*13)[..., None]
    return np.clip(q, 0, 255).astype(np.uint8)
def casco(q, x, y, e, ang=0., c=OFF):
    """navio visto de cima, proa para cima"""
    P = np.float32([(0, -95), (20, -60), (25, 0), (24, 70), (16, 84), (-16, 84), (-24, 70), (-25, 0), (-20, -60)])*e; co, s = np.cos(ang), np.sin(ang); R_ = np.float32(((co, s), (-s, co))); f = lambda p: np.int32((p@R_+np.float32((x, y)))*16)[None]
    cv2.fillPoly(q, f(P)+np.int32((110, 140)), (10, 12, 10), cv2.LINE_AA, 4); cv2.fillPoly(q, f(P), c, cv2.LINE_AA, 4); K = tuple(int(v*.55) for v in c)
    for a, b in ((-38, -12), (-4, 22)): cv2.fillPoly(q, f(np.float32([(-15, a), (15, a), (15, b), (-15, b)])*e), K, cv2.LINE_AA, 4)
    cv2.fillPoly(q, f(np.float32([(-18, 40), (18, 40), (18, 64), (-18, 64)])*e), FERRO, cv2.LINE_AA, 4)
def carta1959(tw):
    """cinco rompimentos e a rota do pesqueiro, posições ilustrativas: o último grupo em linha, como na nota"""
    B = [(250, 560), (560, 690), (610, 800), (665, 920), (715, 1030)]
    def d(q, t, D, n):
        z = 1+.07*t/D; q[:] = mar_(); k = lin(t/(D*.92)); y = 430+720*k; X = lambda v: 250+(v-430)*.66+60*np.sin((v-430)/170)
        v = np.arange(430, y, 26)
        for i, a in enumerate(v):
            if i % 2 == 0: cv2.line(q, (int(X(a)), int(a)), (int(X(a+20)), int(a+20)), OFF, 6, cv2.LINE_AA)
        for i, (bx, by) in enumerate(B):
            o = t-tw-i*.24; cv2.line(q, (0, by+int((bx)*.12)), (W, by-int((W-bx)*.12)), (120, 120, 112), 5, cv2.LINE_AA)
            if o > 0:
                g = 34*(1+1.2*np.exp(-o*14)); cv2.line(q, (int(bx-g), int(by-g)), (int(bx+g), int(by+g)), VERM, 15, cv2.LINE_AA); cv2.line(q, (int(bx+g), int(by-g)), (int(bx-g), int(by+g)), VERM, 15, cv2.LINE_AA)
        casco(q, X(y), y, 1.05, np.arctan2(.66+.35*np.cos((y-430)/170), 1)+np.pi); q[:] = cv2.warpAffine(q, np.float32([[z, 0, W/2*(1-z)], [0, z, 800*(1-z)]]), (W, H)); nota(q); esc(q, 'POSITIONS NOT EXACT', W/2, SY, 34, OFF, 'mono', .9, sombra=.9); ilus(q)
    d.classe = 'graf'; return d
def abordagem():
    """o navio da Marinha encosta e um bote com cinco homens atravessa"""
    def d(q, t, D, n):
        q[:] = mar_(); k = ease(t/(D*.5)); b = ease((t-D*.38)/(D*.5)); casco(q, 700, 690+10*np.sin(t*2), 2.3, .12); x, y = 300, 1500-640*k; casco(q, x, y, 2.9, .05, hx('#9AA7AC')); bx, by = x+60+(590-x-60)*b, y-60-(y-60-740)*b
        for j in range(12): a = (j/12+t*.8) % 1; cv2.circle(q, (int(x+(-1)**j*(60+70*a)), int(y+230+150*a)), int(6+16*(1-a)), (150, 158, 150), 2, cv2.LINE_AA)
        if b > 0:
            cv2.ellipse(q, (int(bx), int(by)), (62, 26), -18, 0, 360, hx('#5B6B70'), -1, cv2.LINE_AA); [cv2.circle(q, (int(bx-40+20*j), int(by+13-6.5*j)), 9, AMAR, -1, cv2.LINE_AA) for j in range(5)]
        nota(q); esc(q, 'USS ROY O. HALE', 300, y+330 if y+330 < 1130 else 1130, 60, OFF, sombra=.95, op=k); esc(q, 'SOVIET TRAWLER', 720, 430, 60, OFF, sombra=.95); ilus(q)
    d.classe = 'graf'; return d
def golfo():
    def d(q, t, D, n):
        k = ease(t/(D*.75)); la0, lo0, R = 45+13.5*k, 5+20*k, 200+520*k; globo(q, t, ('FINLAND',), la=la0, lo=lo0, R=R, cx_=270, cy_=420, luz=(-.3, .5, .8)); x, y, z = proj(59.9, 25.2, 1, la0, lo0, R, 270, 420); ponto(q, x, y, AMAR, 18); esc(q, 'GULF OF FINLAND', W/2, y+120, 104, OFF, op=sai((t-.5)/.15), sombra=.95); ilus(q)
    d.classe = 'graf'; return d
def nove(tp):
    """vista de cima: o navio passa por nove cabos e um gasoduto, arrastando a corrente"""
    def d(q, t, D, n):
        q[:] = mar_(); k = t/D; U = lambda s: 620*s-150; av = 8*min(1, t/max(.3, tp-.45)) if t < tp-.1 else min(9.9, 8+(t-tp+.1)*5.5); xs, ys = 540+26*np.sin(t*2.1), 690; feitos = 0
        for i in range(10):
            y = ys+150+(av-i)*175-175; pipe = i == 9; on = y > ys-90; feitos += on and not pipe
            if not -60 < y < H+60: continue
            c = (hx('#C8452F') if pipe else AMAR) if on else (128, 126, 116); xx = np.arange(-20, W+40, 20); yy = y+16*np.sin(xx/210+i*1.3); P = np.int32(np.stack([xx, yy], 1))[None]
            cv2.polylines(q, P+np.int32((6, 8)), False, (14, 20, 16), 34 if pipe else 12, cv2.LINE_AA); cv2.polylines(q, P, False, c, 30 if pipe else 9, cv2.LINE_AA)
        v = np.arange(0, 620, 21)
        for j, a in enumerate(v): px = xs+10*np.sin(t*5-a/60)*a/300; cv2.ellipse(q, (int(px), int(ys+95+a)), (7, 12) if j % 2 else (4, 12), 0, 0, 360, FERRO if a else OFF, 4, cv2.LINE_AA)
        casco(q, xs, ys, 1.35, .03*np.sin(t*2)); nota(q); m = min(9, feitos); pip = t > tp
        esc(q, 'GAS PIPELINE' if pip else (f'{m} CABLES' if m != 1 else '1 CABLE'), W/2, 1310, 128 if pip else 190, (110, 130, 240) if pip else AMAR, sombra=.95); esc(q, 'POSITIONS NOT EXACT', W/2, SY, 34, OFF, 'mono', .9, sombra=.9); ilus(q)
    d.classe = 'graf'; return d
def corte_(modo, t1=9., t2=9., t3=9.):
    """navio de lado, corrente até o fundo. modo 'radio' = a chamada; 'sabiam' = luz na corrente"""
    def d(q, t, D, n):
        y = np.arange(H, dtype=np.float32)[:, None, None]; sup, chao = 700, 1130; ceu_ = np.float32((52, 44, 36))*(.6+.9*y/sup); ag = np.float32((92, 74, 24))*(1.05-.75*np.clip((y-sup)/(chao-sup), 0, 1)); ar = np.float32(AREIA)*(.62-.35*np.clip((y-chao)/500, 0, 1)); q[:] = np.clip(np.where(y < sup, ceu_, np.where(y < chao, ag, ar)), 0, 255).astype(np.uint8)
        xx = np.arange(-20, W+40, 20); on = lambda x: sup+9*np.sin(x/90+t*3)+5*np.sin(x/37-t*4); sx, sy = 690, sup+5*np.sin(t*2.2)
        P = np.float32([(-250, -95), (250, -95), (225, 30), (-205, 30)])+np.float32((sx, sy)); cv2.fillPoly(q, [np.int32(P)], hx('#8E3B2A'), cv2.LINE_AA); cv2.rectangle(q, (int(sx+120), int(sy-215)), (int(sx+205), int(sy-95)), OFF, -1, cv2.LINE_AA); cv2.rectangle(q, (int(sx+130), int(sy-200)), (int(sx+195), int(sy-178)), GRAF, -1); cv2.rectangle(q, (int(sx-170), int(sy-130)), (int(sx+90), int(sy-95)), hx('#5B6B70'), -1)
        w = q[int(sup-20):int(sup+70)]; P2 = np.int32(np.concatenate([np.stack([xx, on(xx)], 1), [(W+40, sup+70), (-20, sup+70)]])); f = q.copy(); cv2.fillPoly(f, [P2], (104, 84, 30), cv2.LINE_AA); q[:] = cv2.addWeighted(f, .8, q, .2, 0); luz_ = sai((t-t1)/.3) if modo == 'sabiam' else 0
        x0, y0, x1, y1 = sx-225, sy-40, sx+150, chao+2; s = np.linspace(0, 1, 40); cu = np.stack([x0+(x1-x0)*s**1.6, y0+(y1-y0)*s**.8+6*np.sin(s*9-t*5)], 1); cu = np.concatenate([cu, np.stack([np.linspace(x1, W+60, 16), np.full(16, chao+4)+3*np.sin(np.arange(16)-t*9)], 1)]); ac = np.cumsum(np.r_[0, np.hypot(*np.diff(cu, axis=0).T)]); u = np.arange(0, ac[-1], 21); px, py = np.interp(u, ac, cu[:, 0]), np.interp(u, ac, cu[:, 1]); cc = tuple(int(a+(b-a)*luz_) for a, b in zip(FERRO, AMAR))
        if luz_: [brilho_(q, px[i], py[i], 34, AMAR, .30*luz_) for i in range(0, len(px), 3)]
        for i in range(len(px)-1): cv2.ellipse(q, (int(px[i]), int(py[i])), (12, 7 if i % 2 else 3), float(np.degrees(np.arctan2(py[i+1]-py[i], px[i+1]-px[i]))), 0, 360, cc, 5, cv2.LINE_AA)
        r = np.random.default_rng(1); f = q.copy()
        for i in range(46): a = (r.uniform()+t*.55) % 1; cv2.circle(f, (int(x1+r.uniform(-40, 420)+a*130), int(chao-4-a*r.uniform(20, 130))), int(10+40*a), hx('#9A8A66'), -1, cv2.LINE_AA)
        q[:] = cv2.addWeighted(f, .32, q, .68, 0)
        if modo == 'radio':
            for tt, ox, oy, di in ((t1, 120, 560, 1), (t2, sx+160, sy-240, -1)):
                o = t-tt
                if 0 < o < 1.5:
                    for j in range(3): a = o*1.5-j*.25; f = q.copy(); 0 < a < 1.2 and cv2.ellipse(f, (int(ox), int(oy)), (int(60+360*a), int(60+360*a)), 0, *((-35, 35) if di > 0 else (150, 210)), AMAR, 11, cv2.LINE_AA); q[:] = cv2.addWeighted(f, lin(1.2-a), q, 1-lin(1.2-a), 0)
            cv2.line(q, (120, 700), (120, 560), OFF, 12, cv2.LINE_AA); cv2.circle(q, (120, 560), 20, VERM, -1, cv2.LINE_AA); cv2.fillPoly(q, [np.int32([(0, 720), (0, 660), (150, 680), (230, 740), (0, 760)])], hx('#3C4A3E'), cv2.LINE_AA)
        nota(q); ilus(q)
    d.classe = 'graf'; return d
def pena(ta, tb, tc):
    """cartão nosso com a decisão"""
    def d(q, t, D, n):
        q[:] = grade(); nota(q); esc(q, 'HELSINKI DISTRICT COURT, NOV 5, 2026', W/2, SY, 34, OFF, 'mono', .95, sombra=.9)
        for nm, v, y, t0, x in (('CAPTAIN', '3 YEARS 6 MONTHS', 540, ta, -1), ('BOSUN', '2 YEARS 10 MONTHS', 865, tb, 1)):
            k = sai((t-t0)/.2)
            if t < t0: continue
            X = x*900*(1-k); cx(q, 60+X, y-135, W-60+X, y+155, OFF, .96); cx(q, 60+X, y-135, 82+X, y+155, VERM, 1); esc(q, nm, 120+X, y-70, 74, hx('#5A5A54'), al='e'); esc(q, v, 120+X, y+52, 82, GRAF, al='e')
        o = t-tc
        if o > 0: letrao(q, [('UNDER APPEAL', 165, AMAR)], o, 1120)
        ilus(q)
    d.classe = 'graf'; return d
def quem(ta, tb):
    """o que ficou sem resposta"""
    def d(q, t, D, n):
        q[:] = grade(); nota(q); k = sai(t/.2); esc(q, 'WHO LOWERED THE ANCHOR?', W/2, 440, 60, OFF, op=k, sombra=.9)
        for nm, x in (('CAPTAIN', 290), ('BOSUN', 790)):
            y = 700+300*(1-k); cv2.circle(q, (x, int(y-90)), 62, (120, 124, 118), -1, cv2.LINE_AA); cv2.ellipse(q, (x, int(y+110)), (125, 120), 0, 180, 360, (120, 124, 118), -1, cv2.LINE_AA); esc(q, nm, x, y+165, 74, OFF, sombra=.9)
            o = t-ta
            if o > 0: w = 400; e = 1+.7*np.exp(-o*15); cx(q, x-w/2*e, y-40-48*e, x+w/2*e, y-40+48*e, VERM, sai(o/.1)*.96); esc(q, 'NOT ALLEGED', x, y-40, 52, OFF, op=sai(o/.1), esca=e)
        o = t-tb
        if o > 0: cx(q, 120, 975, 960, 1130, OFF, sai(o/.12)*.96); esc(q, 'COURT STATEMENT: NOT SAID', W/2, 1052, 50, GRAF, op=sai(o/.12)) 
        ilus(q)
    d.classe = 'graf'; return d
def planos():
    I = em; P = []; Z, FL = 'zoom', 'flash'
    def p(t, d, *sons): P.append((max(0, t-.04) if t > .1 else 0., d)); [EVENTOS.append((t+(s[1] if isinstance(s, tuple) else 0), s[0] if isinstance(s, tuple) else s)) for s in sons]
    m = lambda a, b: MUDO.append((a-.05, b+.01)); F = lambda c, ini, cr=NV, **k: filme(c, cr, ini=ini, **k); tem = lambda a: os.path.exists(AQ+f'fotos/{a}.jpg')
    # 1959
    a = I('a plane'); b = I('you cut'); p(0, bate(pancada(cena('abertura', 0, .95, z=1.0, z1=1.10, f0=(.5, .45)), 0, f=1.0), .03, [('1959', 400, AMAR)], 1290, a-.16), ('impacto', 0)); m(0, a)
    c = I('Then the'); p(b, pagina('p-556', DS+' · P. 556', (790, 1000), (1158, 372), 1.62, [(1022, 306, 1462, 338), (856, 338, 1462, 370), (856, 370, 1462, 402), (856, 402, 996, 434)], .30, .28, .5), ('papel', .05), ('impacto_leve', .45))
    f = I('Five'); p(c, entra(foto('hale', 'USS ROY O. HALE, FEB 26, 1959', 1.0, 1.15, (.42, .5), (.58, .5), alt=1300, cy=760) if tem('hale') else abordagem(), Z), 'whoosh')
    a = I('The ship sailed'); g = I('No guns')-f; p(f, bate(pagina('p-556', DS+' · P. 556', (1000, 800), (1150, 925), 1.66, [(848, 888, 1455, 920), (848, 922, 1096, 954)], .12, .22, .35), g, [('NO GUNS', 230, AMAR)], 1300), ('papel', .02), ('impacto', g)); m(f+g, a)
    w = I('near every'); s = I('Moscow'); p(a, entra(carta1959(w-a), 'esq'), 'whoosh', *[('pop', w-a+i*.24) for i in range(5)])
    a = I("New Year's"); p(s, pagina('p-558', DS+' · P. 558', (560, 900), (492, 1185), 1.66, [(188, 1177, 792, 1207)], I('no damage')-s, .45, .5), ('papel', .05), ('impacto_leve', I('no damage')-s))
    # 2025
    b = I('Another'); p(a, selo(entra(F('longe', 0., NB, z=1.0, z1=1.12, fx=.38, fx1=.44, alt=1920), FL), 'DEC 31, 2025', .12, tam=118, y=470), 'impacto', ('pop', .12)); p(b, entra(golfo(), Z), 'whoosh')
    a = I('This one'); b = I('For about'); p(a, entra(F('agua', 2.4, vel=1.1, z=1.0, z1=1.15, fx=.52), 'cima'), 'whoosh'); k_ = I('130'); c = I('It crosses'); p(b, entra(cena('corrente', 0., 1.15, [(k_-b, [('130 KM', 265, AMAR)])], 1290, z=1.0, z1=1.12, f0=(.45, .5)), Z), ('zoom', 0), ('impacto', k_-b)); m(k_, c)
    a = I('Two cables'); g = I('and a gas')-c; p(c, entra(nove(g), 'cima'), 'whoosh', ('contagem', .1), ('impacto_leve', g+.1)); m(c, a)
    b = I('But most'); g = I('damaged')-a; p(a, entra(cena('corrente', 2.55, 1.3, [(.05, [('2 CABLES', 180, OFF)]), (g, [('2 CABLES', 180, OFF), ('DAMAGED', 195, VERM)])], 1230, z=1.15, z1=1.3, f0=(.5, .62)), FL), ('impacto', 0), ('impacto', g)); m(a, b)
    # acidente ou não
    x = I('accidents')-b; a = I('Fishing'); p(b, bate(entra(F('cabo', .1, EX, z=1.0, z1=1.15, fx=.47, fx1=.5), 'esq'), x, [('ACCIDENTS', 220, AMAR)], 1290), 'whoosh', ('impacto_leve', x)); m(b+x, a); c = I('Anchors'); d_ = I('So how'); p(a, entra(cena('abertura', 3.3, 1., z=1.7, z1=1.85, f0=(.42, .68)), 'dir'), 'pop'); p(c, entra(F('elo', 5.5, NV.replace('2026', '2023'), vel=1., z=1.0, z1=1.1, fx=.45), Z), 'pop')
    a = I('Finnish'); g = I('prove')-d_; p(d_, bate(entra(F('mao', .3, EX, z=1.05, z1=1.35, fx=.47), Z), g, [('PROVE IT', 220, OFF), ("WASN'T?", 240, AMAR)], 1230), 'zoom', ('impacto', g)); m(d_+g, a)
    b = I('check your'); c = I('The court'); p(a, entra(F('radar', 2.6, NB, vel=.9, z=1.0, z1=1.12, fx=.42), 'dir'), 'whoosh'); p(b, entra(corte_('radio', .05, I('The ship says')-b+.1), Z), ('pop', 0), ('pop', I('The ship says')-b))
    a = I('November'); g = I('two more')-c; p(c, bate(entra(F('agua', 7.6, vel=1.15, z=1.05, z1=1.2, fx=.5), 'cima'), g, [('+2 HOURS', 280, AMAR)], 1290), 'whoosh', ('impacto', g)); m(c+g, a)
    # a sentença
    b = I('For sabotage'); p(a, selo(entra(foto('fitburg1', 'THE FITBURG, FINLAND, JAN 2026', 1.0, 1.15, (.35, .5), (.6, .5), alt=1500, cy=780) if tem('fitburg1') else F('longe', 3.6, NB, z=1.0, z1=1.12, fx=.46), FL), 'NOV 5, 2026', .12, tam=118, y=470), 'impacto', ('pop', .12))
    c = I('The judges'); p(b, entra(pena(I('the captain')-b, I('The bosun')-b, I('appealed')-b-.1), 'cima'), ('papel', I('the captain')-b), ('papel', I('The bosun')-b), ('impacto', I('appealed')-b-.1)); m(I('have appealed'), c)
    a = I('So who'); p(c, entra(corte_('sabiam', I('must have')-c), Z), 'whoosh', ('impacto_leve', I('must have')-c)); b = I('The charges'); p(a, bate(pancada(entra(F('solta', .1, vel=1., z=1.1, z1=1.25, fx=.64), FL), 0), .1, [('WHO?', 380, AMAR)], 1290), ('impacto', .1)); m(a, b)
    c = I('And this'); p(b, entra(quem(I('say it')-b, I("court's")-b), 'cima'), 'whoosh', ('impacto_leve', I('say it')-b), ('pop', I("court's")-b))
    a = I('first ship'); p(c, entra(F('ondas', 4.6, NB, z=1.0, z1=1.1, fx=.4), 'esq'), 'whoosh'); D_ = DUR-a+.04; p(a, entra(cena('abertura', 2.4, -2.4/D_, z=1.0, z1=1.0, f0=(.5, .45)), Z, saida=False), ('zoom', 0)); return P
