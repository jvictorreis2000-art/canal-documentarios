"""Vinheta do canal (5 s): mapa de linhas finas + rota âmbar -> papel envelhecido com o nome e o carimbo CASE FILE."""
import motor as m
from motor import *
DUR = 5.0; CORTE = 2.35
def plano():
    P = [np.stack([a[:, 0], merc(a[:, 1])], 1) for pr, a, l, h in geo('ne_110m_admin_0_countries') if pr.get('ADM0_A3') != 'ATA']
    A, B = (-77.04, 38.9), (-73.58, 45.5); A, B = (-77.04, 38.9), (13.4, 52.5)
    r = np.random.default_rng(9); w, h = int(m.W*1.1), int(m.H*1.1)
    n = sum(cv2.resize(r.normal(0, a, (h//k+2, w//k+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for k, a in ((420, 13), (140, 6), (24, 2), (2, 2.4)))
    pap = np.clip(np.stack([c*.86+n for c in PAPEL], -1), 0, 255)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); R = random.Random(5); y = 50; bar = []; fx = (h*.36, h*.66)
    while y < h-20:
        x = 110
        while x < w-110 and not fx[0] < y < fx[1]:
            ln = R.randint(18, 120)
            if R.random() < .10: bar.append([x, y-10, x+ln*2, y+10])
            else: d.line([x, y, x+ln, y], fill=70, width=3)
            x += ln+R.randint(10, 28)
        y += R.choice([33, 33, 33, 70])
    for b in bar: d.rectangle(b, fill=235)
    k = np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)[..., None]/255
    pap = np.clip(pap*(1-k*.88), 0, 255).astype(np.uint8)
    tm = 100 if not m.V else 92; nome = CHANNEL_NAME
    t1 = Texto(nome[:-1], tm, PRETO, larg=.95); t2 = Texto('?', tm, tuple(int(c*.86) for c in AMBAR)); car = carimbo('CASE FILE', 50)
    def mapa_(t):
        q = np.empty((m.H, m.W, 3), np.uint8); q[:] = (15, 13, 12)
        k = ease(t/3.4); larg = 215-80*k; lo = -45+16*k; la = merc(30+13*k); e = m.W/larg*(1 if not m.V else 1.8)
        f = lambda x, y: (m.W/2+(x-lo)*e, m.H/2-(y-la)*e)
        for a in P:
            x, y = f(a[:, 0], a[:, 1]); cv2.polylines(q, np.round(np.stack([x, y], 1)*16).astype(np.int32)[None], True, (120, 126, 130), 1, cv2.LINE_AA, 4)
        for g in range(-180, 181, 15): x = int(f(g, 0)[0]); cv2.line(q, (x, 0), (x, m.H), (26, 24, 22), 1)
        s = ease((t-.45)/1.35); (x0, y0), (x1, y1) = f(A[0], merc(A[1])), f(B[0], merc(B[1]))
        u = np.linspace(0, s, 80); X = x0+(x1-x0)*u; Y = y0+(y1-y0)*u-m.H*.42*u*(1-u)
        if s > 0: cv2.polylines(q, np.round(np.stack([X, Y], 1)*16).astype(np.int32)[None], False, AMBAR, 3, cv2.LINE_AA, 4)
        ponto(q, x0, y0, 9, ease((t-.2)/.4)); ponto(q, X[-1], Y[-1], 7 if s < 1 else 10, 1 if s > 0 else 0)
        return (q*ease(t/.35)).astype(np.uint8)
    def p(t, d):
        if t < CORTE: return mapa_(t)
        u = t-CORTE; e = 1.0+.025*u/2.6
        q = cv2.warpAffine(pap, np.float32([[e, 0, (m.W-w*e)/2], [0, e, (m.H-h*e)/2]]), (m.W, m.H)); cy = m.H*.49
        la = t1.f.getlength(nome[:-1]); lq = t2.f.getlength('?')
        if m.V:
            t1.por(q, m.W/2, cy, fade(u, .1, .35), e); 
        else:
            x0 = m.W/2-(la+lq)/2; t1.por(q, m.W/2+(x0+la/2-m.W/2)*e, cy, fade(u, .1, .35), e); t2.por(q, m.W/2+(x0+la+lq/2-m.W/2)*e, cy, fade(u, .55, .3), e)
        if u > 1.0: k = ease((u-1.0)/.14); car.por(q, m.W/2+330*m.S, cy+125*m.S, .92*k, 1.5-.5*k)
        q = cv2.convertScaleAbs(q, alpha=.95*(1-ease((t-4.75)/.25)))
        return q
    return p
