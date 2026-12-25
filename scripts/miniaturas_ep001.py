"""3 miniaturas 1280x720 do EP001 (uma por título)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np, motor as m
from motor import *
m.config(1920, 1080); EP = RAIZ+'/episodios/ep001/'
def foto(n, x0, y0, larg, ganho=1.0):
    a = cv2.imread(f'{EP}recon/R{n:02d}_imagem.jpg'); h = int(larg*9/16); a = a[y0:y0+h, x0:x0+larg]
    return np.clip(cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA).astype(np.float32)*ganho, 0, 255)
def sombra(a, f):  # f(x,y) -> 0..1 multiplicador
    y, x = np.mgrid[0:1080, 0:1920]; return a*np.clip(f(x/1920, y/1080), 0, 1)[..., None].astype(np.float32)
def txt(q, t, x, y, tam, cor=BRANCO):
    T = Texto(t, tam, cor, 'serif', larg=2); w = T.f.getlength(t); T.a = cv2.dilate(T.a, np.ones((5, 5), np.uint8))  # engrossa a serifa
    s = cv2.GaussianBlur(cv2.dilate(T.a, np.ones((13, 13), np.uint8)), (0, 0), 12); mistura_seg(q, s, x+w/2, y, (0, 0, 0), .85); T.por(q, x+w/2, y)
def tarjas(q, cx, cy, linhas, sem):
    R = random.Random(sem)
    for i in range(linhas):
        y = cy+i*34; x = cx
        while x < cx+620:
            l = R.randint(40, 150); cv2.rectangle(q, (x, y), (x+l, y+(20 if R.random() < .3 else 4)), (10, 10, 12), -1); x += l+R.randint(14, 30)
def salva(q, n):
    q = cv2.resize(q.astype(np.uint8), (1280, 720), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{EP}saida/miniatura_{n}.jpg', q, [1, 94]); return q
def car(q, t, x, y, tam, op=1.):
    T = carimbo(t, tam); T.cor = (52, 48, 214)
    T.por(q, x, y, op)
os.makedirs(EP+'saida', exist_ok=True); F = []
# 1: caixa esquecida
a = foto(3, 0, 180, 2000, 1.25); a = sombra(a, lambda x, y: .12+1.1*np.clip((x-.3)*2.6, 0, 1)); q = a.astype(np.uint8)
txt(q, 'THEY', 90, 320, 196); txt(q, 'MISSED', 90, 545, 196); txt(q, 'SOME', 90, 770, 196, AMBAR); car(q, 'DESTROY', 1390, 660, 116)
F.append(salva(q, 1))
# 2: pastas
a = foto(16, 250, 0, 2470, 1.2); a = sombra(a, lambda x, y: .25+.95*np.clip((.72-y)*2.6, 0, 1)); q = a.astype(np.uint8)
txt(q, 'WHAT', 90, 700, 210); txt(q, 'SURVIVED', 90, 925, 250, AMBAR); car(q, 'CASE FILE', 1560, 190, 84)
F.append(salva(q, 2))
# 3: memorando real
import cenas_ep001 as E
c = E.cena(1); q = c.quadro(c.dur-1.2).copy()  # documento real: sem carimbo por cima
q = sombra(np.clip(q.astype(np.float32)*1.3, 0, 255), lambda x, y: np.where(y < .56, .35+.65*np.clip(y*2.6, 0, 1), np.clip(1-(y-.56)*6.5, .05, 1))).astype(np.uint8)
txt(q, 'DESTROYED', 90, 900, 220); txt(q, '?', 90+Texto('DESTROYED', 220, larg=2).f.getlength('DESTROYED'), 900, 220, AMBAR)
F.append(salva(q, 3))
cv2.imwrite('/tmp/claude-0/s/400318179093/scratchpad/mini.jpg', np.vstack(F+[np.hstack([cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA) for f in F]+[np.zeros((180, 320, 3), np.uint8)])]))
