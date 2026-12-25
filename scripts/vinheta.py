"""Vinheta do canal (5 s): a pasta com o "?" acende sob a luminária -> corredor de arquivo com o nome do canal."""
import motor as m
from motor import *
DUR = 5.0; CORTE = 2.3
def _cobre(a, w, h, foco=(.5, .5)):
    k = max(w/a.shape[1], h/a.shape[0]); a = cv2.resize(a, None, fx=k+.001, fy=k+.001, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    y = int((a.shape[0]-h)*foco[1]); x = int((a.shape[1]-w)*foco[0]); return a[y:y+h, x:x+w]
def plano():
    w, h = int(m.W*1.05), int(m.H*1.05)
    pasta = _cobre(cv2.imread(RAIZ+'/assets/marca/canal/foto_perfil_2048.png'), w, h, (.5, .5))
    arq = cv2.imread(RAIZ+'/episodios/ep001/recon/R01_imagem.jpg').astype(np.float32); arq *= np.array([1.06, .98, .90], np.float32)
    arq = _cobre(np.clip(arq*.62, 0, 255).astype(np.uint8), w, h)
    nome = CHANNEL_NAME.upper(); V = m.V; tm = 98 if not V else 104
    L = [nome] if not V else ['HAS ANYONE', 'TOLD YOU', 'THIS?']
    T = [(Texto(l.rstrip('?'), tm, larg=.98), Texto('?', tm, AMBAR) if l.endswith('?') else None, l) for l in L]
    ss = [cv2.GaussianBlur(cv2.dilate(a.a, np.ones((9, 9), np.uint8)), (0, 0), 14) for a, _, _ in T]
    def zoom(im, e, cy=.5):
        return cv2.warpAffine(im, np.float32([[e, 0, (m.W-w*e)/2], [0, e, m.H*.5-h*e*cy]]), (m.W, m.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def luz(t):  # a lâmpada falha uma vez e firma
        if t < .18: return 0.
        if t < .28: return .55
        if t < .42: return .10
        return .35+.65*ease((t-.42)/.35)
    def p(t, d):
        if t < CORTE: return m.acabamento(cv2.convertScaleAbs(zoom(pasta, 1.0+.16*ease(t/2.6), .5), alpha=.96*luz(t)), int(t*30))
        u = t-CORTE; q = m.acabamento(zoom(arq, 1.0+.05*u/2.7), int(t*30)); cy = m.H*.5; e = 1+.012*u
        for i, ((a, b, l), s) in enumerate(zip(T, ss)):
            y = cy+(i-(len(T)-1)/2)*tm*1.35; la = a.f.getlength(l.rstrip('?')); lq = b.f.getlength('?') if b else 0; x0 = m.W/2-(la+lq)/2; o = fade(u, .05, .35)
            mistura_seg(q, s, x0+la/2, y, (0, 0, 0), .8*o); a.por(q, m.W/2+(x0+la/2-m.W/2)*e, y, o, e)
            if b: b.por(q, m.W/2+(x0+la+lq/2-m.W/2)*e, y, fade(u, .75, .3), e)
        k = 330*ease((u-.5)/.8); ret(q, m.W/2-k, cy+(len(T)*.5)*tm*1.35+18, m.W/2+k, cy+(len(T)*.5)*tm*1.35+21, AMBAR, 1.)
        return cv2.convertScaleAbs(q, alpha=1-ease((t-4.7)/.3))
    return p
