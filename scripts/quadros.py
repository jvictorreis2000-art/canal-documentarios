"""Folha de contato: um quadro de cada plano (a 70% do plano). uso: quadros.py saida.jpg [v] cena cena ..."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import motor as m, numpy as np, cv2, time
out = sys.argv[1]; a = sys.argv[2:]
if a[0] == 'v': m.config(1080, 1920); a = a[1:]
import cenas_ep001 as E
F = []
for n in map(int, a):
    c = E.cena(n); fim = [x[0] for x in c.p[1:]]+[c.dur]
    for x, f in zip(c.p, fim):
        t = x[0]+(f-x[0])*.8; t0 = time.time(); q = m.acabamento(c.quadro(t), int(t*30)); dt = time.time()-t0
        q = cv2.resize(q, None, fx=640/m.W if not m.V else 300/m.W, fy=640/m.W if not m.V else 300/m.W, interpolation=cv2.INTER_AREA)
        cv2.putText(q, f'c{n} {t:.1f} {dt*1000:.0f}ms', (8, 18), 0, .5, (0, 255, 255), 1); F.append(q)
k = 4 if not m.V else 8
while len(F) % k: F.append(np.zeros_like(F[0]))
cv2.imwrite(out, np.vstack([np.hstack(F[i:i+k]) for i in range(0, len(F), k)]))
