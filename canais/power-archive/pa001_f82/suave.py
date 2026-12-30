"""efeitos macios: menos transições, sem agudos ásperos, entrada gradual e teto de volume abaixo da voz (que fica em -20/-23 dB)"""
import numpy as np
GANHO = {'impacto': -7, 'impacto_leve': -5, 'carimbo': -6, 'whoosh': -6, 'zoom': -5, 'pop': -5, 'contagem': -5, 'maquina': -6}
def teto(S, x, lim):
    """abaixa só o que passa do limite, sem estalo"""
    e = np.sqrt(S.suave((x**2).mean(1), .08))+1e-9; g = np.minimum(1, S.db(lim)/e); k = int(.12*S.SR)
    b = g[:len(g)//480*480].reshape(-1, 480).min(1); m = np.array([b[max(0, i-6):i+13].min() for i in range(len(b))]); m = np.convolve(np.pad(m, 6, 'edge'), np.ones(13)/13, 'valid')
    return x*np.interp(np.arange(len(x)), np.arange(len(m))*480+240, m)[:, None]
def efeitos(S, ev, n):
    fx = np.zeros((n, 2)); ult = -9
    for t, k in sorted(ev):
        if k in ('whoosh', 'zoom'):
            if t-ult < 7: continue           # no máximo uma transição a cada 7 s
            ult = t
        fx += S.efeitos([(t, k)], n)*S.db(GANHO.get(k, -5))
    return teto(S, S.corta(fx, 2200), -31)
def avioes(S, a): return teto(S, S.corta(a, 1800)*S.db(-3), -30.5)
