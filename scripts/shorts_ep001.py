"""4 Shorts verticais (1080x1920) com legendas queimadas. uso: shorts_ep001.py [1 2 3 4]"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
EP = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../episodios/ep001')+'/'
# (gancho, trechos [(cena, ini, fim)], nome)
SH = {1: ('gancho_S1_1', [(1,7.3,20.45),(2,2.2,16.85),(2,16.93,28.3),(2,28.5,33.33)], 'the_files_they_missed'),
      2: ('gancho_S2_1', [(6,.0,14.95),(6,17.6,27.6),(7,39.6,50.6),(8,0,6.65),(8,36.0,43.75)], 'frank_olson'),
      3: ('gancho_S3_1', [(13,0,22.0),(14,0,16.6),(14,16.8,23.1)], 'the_allan_memorial'),
      4: ('gancho_S4_1', [(17,0,22.0),(18,5.5,12.6),(18,12.7,25.6),(18,25.75,28.9)], 'no_one_was_charged')}
FIM = 2.6
def faz(k):
    import motor as m, cenas_ep001 as E, som_ep001 as S, cv2
    from render import ffw
    m.config(1080, 1920); g, tr, nome = SH[k]
    G = json.load(open(f'{EP}narracao/{g}.json')); dg = round((G['duracao']+.15)*30)/30
    gv = {1: lambda: E.Vd(1), 2: lambda: E.Vd(6), 3: lambda: E.I(14, z0=1.02, z1=1.12), 4: lambda: E.I(3, z0=1.02, z1=1.12)}[k]()
    seg = [(0., dg, lambda t, d=dg: gv(t, d))]; pal = [(w, a, b) for w, a, b in G['palavras']]; T = dg; C = {}
    N = int(round(dg*S.SR)); v = np.zeros((N, 2)); x = S.ler(f'{EP}narracao/{g}.mp3'); x = x*(S.db(-20)/S.rms(x[np.abs(x).max(1) > S.db(-40)])); S.soma(v, x, 0)
    d = S.laco(S.sfx('drone_grave_1'), N); fx = np.zeros((N, 2)); i = S.sfx('impacto_grave_1'); S.soma(fx, i*(S.db(-12)/abs(i).max()), 0); som = [(v, d*(S.db(-27)/S.rms(d)), fx)]
    for n, a, b in tr:
        b = min(b, E.DUR[n]); L = round((b-a)*30)/30
        if n not in C: C[n] = (E.cena(n), S.cena_som(n, E.DUR[n]))
        c, s = C[n]; seg.append((T, T+L, lambda t, c=c, a=a: c.quadro(min(a+t, c.dur-.04))))
        for w, p, q in json.load(open(f'{EP}narracao/ep001_cena{n:02d}.json'))['palavras']:
            if p >= a-.05 and q <= b+.25: pal.append((w, p-a+T, q-a+T))
        i0 = int(a*S.SR); n1 = int(round(L*S.SR)); y = []
        for z in s: z = z[i0:i0+n1]; z = np.concatenate([z, np.zeros((n1-len(z), 2))]); y.append(S.borda(z, .02, .04))
        som.append(tuple(y)); T += L
    n1 = int(FIM*S.SR); d = S.laco(S.sfx('drone_grave_1'), n1); im = S.sfx('impacto_grave_2'); fx = np.zeros((n1, 2)); S.soma(fx, im*(S.db(-13)/abs(im).max()), .05)
    som.append((np.zeros((n1, 2)), S.borda(d*(S.db(-26)/S.rms(d)), 0, .8), fx)); TT = T+FIM
    # legendas: 2 a 4 palavras
    bl = []; at = []
    for i, w in enumerate(pal):
        at.append(w); tx = ' '.join(x[0] for x in at)
        if len(at) >= 4 or len(tx) >= 20 or tx[-1] in '.,?!:"”' or i == len(pal)-1 or pal[i+1][1]-w[2] > .5: bl.append([at[0][1], w[2]+.12, tx]); at = []
    for a, b in zip(bl, bl[1:]): a[1] = b[0] if b[0]-a[1] < .35 else a[1]
    LG = [(a, b, m.Texto(t, 104, m.BRANCO, 'interb', esp=1.2), m.Texto(t, 104, (0, 0, 0), 'interb', esp=1.2)) for a, b, t in bl]
    t1 = m.Texto('Full story\non the channel.', 118); t2 = m.Texto(m.HANDLE, 50, m.AMBAR, 'mono')
    def final(t): 
        q = m.fundo(t); q = t1.por(q, 540, 860, m.fade(t, .1, .35), 1+.02*t); return t2.por(q, 540, 1090, m.fade(t, .5, .35))
    os.makedirs(EP+'render', exist_ok=True); p = ffw(f'{EP}render/s{k}.mp4', 1080, 1920); NQ = round(TT*30); prova = []
    for i in range(NQ):
        t = i/30
        if t >= T: q = final(t-T)
        else:
            j = max(z for z, s in enumerate(seg) if s[0] <= t+1e-6); q = seg[j][2](t-seg[j][0])
        q = m.acabamento(q, i)
        for a, b, x, s in LG:
            if a-.02 <= t < b and t < T:
                y = 1330; o = 1.
                s = cv2.GaussianBlur(cv2.dilate(x.a, np.ones((9, 9), np.uint8)), (0, 0), 5); m.mistura_seg(q, s, 540, y, (0, 0, 0), .9); x.por(q, 540, y, o)
        p.stdin.write(q.tobytes())
        if i % max(1, NQ//8) == NQ//16: prova.append(cv2.resize(q, (360, 640), interpolation=cv2.INTER_AREA))
    p.stdin.close(); assert p.wait() == 0
    cv2.imwrite(f'{EP}render/prova_s{k}.jpg', np.hstack(prova[:8]))
    mx, _, _ = S.mistura(som); I = S.grava(mx, f'{EP}render/s{k}.wav'); out = f'{EP}saida/short{k}_{nome}.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'{EP}render/s{k}.mp4','-i',f'{EP}render/s{k}.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out], check=True)
    print(f'Short {k}: {TT:.1f}s', flush=True)
if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(EP+'saida', exist_ok=True)
    with Pool(4, maxtasksperchild=1) as p: p.map(faz, [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4], chunksize=1)
