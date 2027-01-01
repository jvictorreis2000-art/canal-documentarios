"""sons por baixo da voz, feitos aqui ou já existentes (custo zero): ronco da explosão e do foguete, bipes do satélite, pulsos da radiação"""
import numpy as np
def extras(S, v, em, AQ):
    m = np.zeros_like(v); X = AQ+'../../../assets/sfx/'; R = np.random.default_rng(3); T = lambda d: np.arange(int(d*S.SR))/S.SR; st = lambda x: np.stack([x, x], 1)
    def ronco(d, sobe=.05, cai=1.2, corte=220):
        x = S.corta(st(np.cumsum(R.normal(0, 1, int(d*S.SR)))*.01), corte); x = S.corta(x, 32, 'high', 2); x /= np.abs(x).max()+1e-9; t = T(d); return x*(np.minimum(t/sobe, 1)*np.exp(-np.maximum(0, t-sobe)/cai))[:, None]
    bipe = lambda f, d=.09: st(np.sin(2*np.pi*f*T(d))*np.hanning(int(d*S.SR)))
    S.soma(m, ronco(3.2)*S.db(-17), .0); S.soma(m, ronco(3.6, .5, 1.6, 300)*S.db(-20), em('carries')-.1); S.soma(m, ronco(1.6, .1, .7)*S.db(-21), em('approach')+.05); S.soma(m, ronco(1.6, .1, .7)*S.db(-21), em('The bomb helped')); S.soma(m, ronco(1.4, .8, .1, 300)*S.db(-24), em('Another test'))
    for a, b, f in ((em("NASA's own")+.2, em('goes silent')+.2, 880), (em('Telstar goes')+.2, em('Telstar is dead')+.2, 1040)):
        t = a
        while t < b: S.soma(m, bipe(f)*S.db(-29), t); t += .55
    S.soma(m, bipe(700, .7)*S.db(-30), em('Telstar is dead')+.55)
    for a, b, n0 in ((em('The problem'), em('July'), 9), (em('Scientists'), em('Just not'), 3), (em('Just not'), em("NASA's report"), 34), (em('Its command'), em('Seven'), 26)):
        for t in R.uniform(a, b, int(n0*(b-a))): S.soma(m, S.borda(st(R.normal(0, 1, 240)*np.exp(-np.arange(240)/45.))*S.db(-31+R.uniform(-4, 2)), .0003, .001), t)     # estalos de contador, baixos
    return m
