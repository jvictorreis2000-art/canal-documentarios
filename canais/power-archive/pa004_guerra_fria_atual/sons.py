"""sons por baixo da voz, feitos aqui (custo zero): ronco dos lançamentos, avião, dados, tecido, batidas da contagem"""
import numpy as np
def extras(S, v, em, AQ):
    m = np.zeros_like(v); R = np.random.default_rng(4); T = lambda d: np.arange(int(d*S.SR))/S.SR; st = lambda x: np.stack([x, x], 1)
    def ronco(d, sobe=.05, cai=1.2, corte=220):
        x = S.corta(st(np.cumsum(R.normal(0, 1, int(d*S.SR)))*.01), corte); x = S.corta(x, 32, 'high', 2); x /= np.abs(x).max()+1e-9; t = T(d); return x*(np.minimum(t/sobe, 1)*np.exp(-np.maximum(0, t-sobe)/cai))[:, None]
    bipe = lambda f, d=.09: st(np.sin(2*np.pi*f*T(d))*np.hanning(int(d*S.SR)))
    for t, d, g in ((em('runs out'), 2.6, -16), (em("So who's"), 2.6, -19), (em('Nobody from'), 2.2, -18)): S.soma(m, ronco(d, .05, 1.1, 260)*S.db(g), t)
    for t in (em('land in'), em('Americans'), em('But the')): S.soma(m, ronco(1.5, .5, .5, 300)*S.db(-25), t)
    S.soma(m, ronco(1.9, 1.2, .3, 180)*S.db(-22), em('And on'))          # a tampa do silo corre
    for a, b, k in ((em('Putin')-.5, em('suspends'), 1), (em('Washington'), em('holding back'), 1), (em('holding back'), em('And on')-.2, 0)):
        t = a
        while t < b: S.soma(m, bipe(880 if k else 620, .06)*S.db(-31), t); t += .14 if k else .42
    t = em('About')
    while t < em('warheads by'): S.soma(m, bipe(520, .04)*S.db(-32), t); t += .07
    for i, t in enumerate((em('Satellites')+.1, em('can still'), em('spot a'))): S.soma(m, bipe(990, .12)*S.db(-29), t)
    return m
