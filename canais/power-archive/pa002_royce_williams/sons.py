"""sons do avião e dos tiros, por baixo da voz; gravações que já tínhamos (custo zero)"""
import numpy as np
def avioes(S, v, em, N, AQ):
    m = np.zeros_like(v); P = AQ+'../pa001_f82/sons/'; X = AQ+'../../../assets/sfx/'
    def ab(p): x = S.ler(p); return S.corta(x-S.corta(x, 150, o=2)*.55, 45, 'high', 2)
    env = lambda x: np.sqrt(S.suave((x**2).mean(1), .25)); d1, d2 = N['depoimento']['d1'], N['depoimento']['d2']
    for t, d in [(.55, -23), (em('what happened'), -26), (em('flies an')+.6, -24), (em('Then comes')+.4, -25), (em('He lands')+.5, -24), (em('In 2026')+.4, -28), (em('describe')+.7, -25)]:
        x = ab(P+'jato_passagem.mp3'); x = x*S.db(d)/env(x).max(); S.soma(m, S.borda(x, .05, .5), t-int(np.argmax(env(x)))/S.SR)
    x = ab(X+'impacto_grave_2.mp3'); x = S.corta(x*S.db(-25)/env(x).max(), 900)        # tiros de navio, distantes e abafados
    for i in range(7): S.soma(m, S.borda(x[:int(.7*S.SR)], .004, .4)*(.7+.3*(i % 2)), em('fire on')+i*.27)
    fala = (np.sqrt(S.suave((v**2).mean(1), .12)) > S.db(-34)).astype(float); m = m*(10**(-4.5*np.clip(S.suave(fala, .2), 0, 1)/20))[:, None]
    for a, b in (d1, (d2[0]-.4, d2[1]+.15)): m[int(a*S.SR):int(b*S.SR)] *= .12                                       # só a voz dele
    return 1.35*m
