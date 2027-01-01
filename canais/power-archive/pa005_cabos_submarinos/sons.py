"""sons por baixo da voz, feitos aqui (custo zero): avião, mar, corrente, rádio"""
import numpy as np
def extras(S, v, em, AQ):
    m = np.zeros_like(v); R = np.random.default_rng(4); T = lambda d: np.arange(int(d*S.SR))/S.SR; st = lambda x: np.stack([x, x], 1); D = len(v)/S.SR-3
    def ruido(d, corte, grave=32): x = S.corta(st(np.cumsum(R.normal(0, 1, int(d*S.SR)))*.01), corte); x = S.corta(x, grave, 'high', 2); return x/(np.abs(x).max()+1e-9)
    def env(d, a, c): t = T(d); return (np.minimum(t/a, 1)*np.minimum((d-t)/c, 1))[:, None]
    def aviao(d): t = T(d); f = 92-16*t/d; x = sum(np.sin(2*np.pi*np.cumsum(f*k)/S.SR+k)/k for k in (1, 2, 3, 4)); return st(x*(1+.3*np.sin(2*np.pi*11*t)))*.3*env(d, .05, d*.7)
    bipe = lambda f, d=.09: st(np.sin(2*np.pi*f*T(d))*np.hanning(int(d*S.SR)))
    S.soma(m, aviao(3.2)*S.db(-15), 0); d = D-em('first ship'); S.soma(m, aviao(d)[::-1]*S.db(-18), em('first ship'))
    for a, b in ((0, em('you cut')), (em('Then the'), em('Five')), (em("New Year's"), em('Another')), (em('This one'), em('For about')), (em('The court'), em('November')), (em('And this'), D)): x = b-a; S.soma(m, ruido(x, 700, 120)*env(x, .15, .25)*S.db(-25), a)
    for a, b, g in ((em('This one'), em('But most'), -21), (em('The court'), em('November'), -21), (em('The judges'), em('So who')+.9, -23)):      # a corrente raspa e bate
        S.soma(m, ruido(b-a, 240)*env(b-a, .1, .3)*S.db(g), a); t = a
        while t < b-.15: x = T(.12); S.soma(m, st(sum(np.sin(2*np.pi*f*x+f) for f in (310, 523, 811))*np.exp(-x*42)/3)*S.db(g-5+R.uniform(-3, 2)), t); t += R.uniform(.13, .24)
    for t in (em('check your')+.05, em('check your')+.2, em('The ship says')+.1, em('The ship says')+.25): S.soma(m, bipe(1150, .07)*S.db(-29), t)
    return m
