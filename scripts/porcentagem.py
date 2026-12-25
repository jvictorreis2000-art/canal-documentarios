"""Mede quanto do episódio é material real. uso: porcentagem.py [ep001]   (vídeo real, foto real, documento real, reconstituição, grafismo) e lista a fonte de cada trecho."""
import sys, os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cenas_ep001 as E
def medir(ORD):
    T = collections.Counter(); L = []; t = 0
    for n in ORD:
        c = E.cena(n); fim = [x[0] for x in c.p[1:]]+[c.dur]
        for (a, p, o), b in zip(c.p, fim):
            k = getattr(p, 'classe', None) or 'graf'
            if k == 'graf' and getattr(p, 'fundo_real', False): k = 'graf_sobre_real'
            T[k] += b-a; L.append((n, t+a, b-a, k, (getattr(p, 'arq', '') or '').split('/')[-1], getattr(p, 'fonte', '') or ''))
        t += c.dur
    return T, L, t
if __name__ == '__main__':
    T, L, tot = medir(E.ORDEM)
    if '-l' in sys.argv:
        for x in L: print(f'c{x[0]:02d} {x[1]//60:.0f}:{x[1]%60:04.1f} {x[2]:.1f}s {x[3]} {x[4]} {x[5]}')
    for k, v in T.most_common(): print(f'{k:16s} {v:6.1f}s {100*v/tot:5.1f}%')
    r = T['video']+T['foto']+T['doc']; print(f'MATERIAL REAL    {r:6.1f}s {100*r/tot:5.1f}%  de {tot:.0f}s')
