"""som dos aviões na cena de cada um, por baixo da voz"""
import numpy as np
def aeronaves(S, v, em, P0, pasta):
    m = np.zeros_like(v)
    def ab(a): x = S.ler(pasta+a+'.mp3'); return S.corta(x-S.corta(x, 150, o=2)*.55, 45, 'high', 2)      # menos subgrave, para soar no celular
    env = lambda x: np.sqrt(S.suave((x**2).mean(1), .25)); nivel = lambda x: env(x).max()
    # passagens: (arquivo, instante do pico, nível em dB)
    for a, t, d in [('f82_passagem', 1.15, -22), ('f82_passagem', em('as one'), -25), ('b29_passagem', em('bombers')+.5, -25), ('f82_passagem', em('one flew')+.6, -26), ('f82_passagem', em('first American')+.5, -23),
                    ('jato_passagem', em('were taking'), -23), ('f82_passagem', em('the last propeller')+.6, -26), ('f82_passagem', em('an era')+.9, -25)]:
        x = ab(a); x = x*S.db(d)/nivel(x); S.soma(m, S.borda(x, .05, .5), t-int(np.argmax(env(x)))/S.SR)
    # contínuos: (arquivo, de, até, nível)
    for a, t0, t1, d in [('motor_partida', P0-.9, em('This is the')+.3, -28), ('f82_cruzeiro', em('The answer')-.3, em('But the war')+.2, -31), ('f82_cruzeiro', em('In February')+.8, em('Then came')+.1, -30), ('f82_cruzeiro', em('an F-82 crew')-.3, em('But jets'), -31)]:
        x = ab(a); x = x*S.db(d)/nivel(x); n = int((t1-t0)*S.SR); f = S.SR//2; c = x.copy()
        if a == 'motor_partida': x = x[:int(4.1*S.SR)]; c = c[int(1.5*S.SR):int(4.1*S.SR)]
        k = np.linspace(0, 1, f)[:, None]
        while len(x) < n: x = np.concatenate([x[:-f], x[-f:]*np.sqrt(1-k)+c[:f]*np.sqrt(k), c[f:]])
        S.soma(m, S.borda(x[:n], .5, .7), t0)
    fala = (np.sqrt(S.suave((v**2).mean(1), .12)) > S.db(-34)).astype(float)
    return 1.35*m*(10**(-4.5*np.clip(S.suave(fala, .2), 0, 1)/20))[:, None]      # cede 4,5 dB quando há voz
