"""Folha de contato: um quadro de cada plano (a 70% do plano). uso: quadros.py saida.jpg [v] cena cena ..."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import motor as m, numpy as np, cv2, time
out = sys.argv[1]; a = sys.argv[2:]
if a[0] == 'v': m.config(1080, 1920); a = a[1:]
import cenas_ep001 as E
from multiprocessing import Pool
def um(n):
    F = []; c = E.cena(n); fim = [x[0] for x in c.p[1:]]+[c.dur]
    for x, f in zip(c.p, fim):
        t = x[0]+(f-x[0])*.75; c.quadro(t); t0 = time.time(); q = c.quadro(t); dt = time.time()-t0; k = (400 if not m.V else 240)/m.W
        q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cv2.putText(q, f'c{n} {x[0]:.1f}+{f-x[0]:.1f} {dt*1000:.0f}ms', (6, 15), 0, .42, (0, 255, 255), 1); F.append(q)
    return F
with Pool(4, maxtasksperchild=1) as p: F = sum(p.map(um, map(int, a), chunksize=1), [])
k = 5 if not m.V else 8
while len(F) % k: F.append(np.zeros_like(F[0]))
cv2.imwrite(out, np.vstack([np.hstack(F[i:i+k]) for i in range(0, len(F), k)]))
