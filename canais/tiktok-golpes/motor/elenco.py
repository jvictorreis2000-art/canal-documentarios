"""transforma o elenco em sequências de quadros 1080x1920 a 30 q/s (elenco/quadros/NOME/0000.jpg).
vídeo: cada quadro uma vez (câmera lenta suave). foto: profundidade (MiDaS) + câmera na mão + luz. uso: python3 elenco.py MODELO.onnx"""
import sys, os, glob, cv2, numpy as np
from multiprocessing import Pool
E = os.path.dirname(os.path.abspath(__file__))+'/../elenco/'; W, H = 1080, 1920
# nome: (segundos, aproximação, desloca x, desloca y, luz do celular)
FOTOS = {'mae_preocupada': (7, .09, 20, 9, .05), 'mae_ligando': (6, .07, -22, 8, 0), 'filho_atende': (5, .07, 24, 6, .0), 'golpista_maos': (7, .12, 16, 14, .10), 'mae_banco': (9, .14, -18, 12, 0), 'filho_selfie': (5, .05, 0, 0, 0)}
def prof(im):
    import onnxruntime as o
    s = o.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider']); i = s.get_inputs()[0]; n = i.shape[2] if isinstance(i.shape[2], int) else 384
    x = cv2.resize(im, (n, n))[:, :, ::-1]/255.; x = ((x-[.485, .456, .406])/[.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32); d = s.run(None, {i.name: x})[0].squeeze()
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC); d = (d-d.min())/(np.ptp(d)+1e-6); return cv2.GaussianBlur(cv2.dilate(d, np.ones((21, 21))), (0, 0), 14).astype(np.float32)
def foto(a):
    k, (seg, z, dx, dy, luz) = a; P = E+'quadros/'+k; os.makedirs(P, exist_ok=True); im = cv2.resize(cv2.imread(E+k+'.png'), (W, H), interpolation=cv2.INTER_AREA); d = prof(im) if dx else np.zeros((H, W), np.float32)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); n = int(seg*30)
    for i in range(n):
        u = i/n; t = i/30; mx = dx*(u*2-1)+4*np.sin(t*1.7)+2.2*np.sin(t*3.9+1); my = dy*(u*2-1)+3.5*np.sin(t*1.3+2)+1.8*np.sin(t*4.6); zz = 1/(1.05+z*u*(.55+.9*d)); rot = .0035*np.sin(t*1.1+.5)
        xx = (X-W/2)*zz; yy = (Y-H*.42)*zz; f = (d-.45); mapx = xx-rot*yy+W/2+mx*f+2.5*np.sin(t*2.3); mapy = yy+rot*xx+H*.42+my*f+2.*np.sin(t*1.9+1)
        o = cv2.remap(im, mapx.astype(np.float32), mapy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if luz: g = 1+luz*(.6*np.sin(t*5.1)+.4*np.sin(t*12.7+2))*np.clip(d, .2, 1)[:, :, None]; o = np.clip(o*g*[1.03, 1, .98], 0, 255).astype(np.uint8)
        cv2.imwrite(f'{P}/{i:04d}.jpg', o, [1, 92])
    return k, n
def filme(f):
    k = os.path.basename(f)[:-4]; P = E+'quadros/'+k; os.makedirs(P, exist_ok=True); v = cv2.VideoCapture(f); i = 0
    while True:
        ok, q = v.read()
        if not ok: return k, i
        h = q.shape[0]; w = int(h*9/16); x = (q.shape[1]-w)//2; q = cv2.resize(q[:, x:x+w], (W, H), interpolation=cv2.INTER_LANCZOS4); q = cv2.addWeighted(q, 1.35, cv2.GaussianBlur(q, (0, 0), 2.2), -.35, 0); cv2.imwrite(f'{P}/{i:04d}.jpg', q, [1, 92]); i += 1
if __name__ == '__main__':
    with Pool(4) as p: a = p.map_async(foto, FOTOS.items(), 1); b = p.map_async(filme, glob.glob(E+'*.mp4'), 1); R = dict(a.get()+b.get())
    import json; json.dump(R, open(E+'quadros.json', 'w')); print(R)
