"""4 Shorts verticais (1080x1920) com legendas queimadas. uso: shorts_ep001.py [1 2 3 4]"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
EP = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../episodios/ep001')+'/'
# (gancho, trechos [(cena, de, até)] em frases da narração, nome, tema da trilha, plano do gancho)
SH = {1: ('gancho_S1_1', [(1,'They were not moved','die with us'),(2,'Four years','twenty years hiding'),(2,'A story about','their memories'),(2,'This is the story','to disappear')], 'the_files_they_missed', 't1_tensao'),
      2: ('gancho_S2_1', [(6,'In November','Fort Detrick'),(6,'On the evening','in the liquor'),(7,'At around','pavement below'),(8,'His family','mentioned the CIA'),(8,'In July','United States government')], 'frank_olson', 't3_luto'),
      3: ('gancho_S3_1', [(13,'In Montreal','who they were'),(14,'Cameron believed','at a time'),(14,'According to','Their jobs')], 'the_allan_memorial', 't3_luto'),
      4: ('gancho_S4_1', [(17,'But the people','Thousands of pages'),(18,'Before','showed eighty-six'),(18,'The Justice','destruction of the records'),(18,'No one was','for MKUltra')], 'no_one_was_charged', 't2_investigacao')}
SOME = {(1,'They were destroyed'), (7,'Frank Olson went'), (18,'No one was')}
FIM = 2.6
def faz(k):
    import motor as m, cenas_ep001 as E, som_ep001 as S, cv2
    from render import ffw
    m.config(1080, 1920); g, tr, nome, tm = SH[k]
    G = json.load(open(f'{EP}narracao/{g}.json')); dg = round((G['duracao']+.1)*30)/30; frio = k in (1, 4); m.tom('frio' if frio else None)
    gv = {1: lambda: [E.Ar(1), E.A('l_fichario', ini=.3)], 2: lambda: [E.F('ny_times_square_1953'), E.Vd(7)], 3: lambda: [E.A('m_formulario', ini=1), E.I(14, z0=1.05, z1=1.2)], 4: lambda: [E.Ar(4), E.A('l_corredor')]}[k]()
    C0 = m.Cena([(0, gv[0]), (dg/2, gv[1])], dg)
    seg = [(0., dg, C0.quadro, frio)]; pal = [(w, a, b) for w, a, b in G['palavras']]; T = dg; C = {}
    N = int(round(dg*S.SR)); v = np.zeros((N, 2)); S.soma(v, S.voz_ok(S.ler(f'{EP}narracao/{g}.mp3')), 0)
    fx = S.efeitos([(0, 'impacto'), (dg/2, 'whoosh')], N); som = [(v, fx)]; some = []
    for n, a, b in tr:
        if n not in C: C[n] = (E.cena(n), S.cena_som(n, E.DUR[n]))
        a = E.anc(n, a); b = min(E.anc(n, b, True)+.22, E.DUR[n]); L = round((b-a)*30)/30
        for q_, x in SOME:
            if q_ == n and a+.5 < E.anc(n, x) < b: some.append(T+E.anc(n, x)-a)
        c, z2 = C[n]; seg.append((T, T+L, lambda t, c=c, a=a: c.quadro(min(a+t, c.dur-.04)), n in E.FRIO))
        for w, p, q in E.palavras(n):
            if p >= a-.05 and q <= b+.05: pal.append((w, p-a+T, q-a+T))
        i0 = int(a*S.SR); n1 = int(round(L*S.SR)); y = []
        for z in z2: z = z[i0:i0+n1]; z = np.concatenate([z, np.zeros((n1-len(z), 2))]); y.append(S.borda(z, .012, .04))
        S.soma(y[1], S.efeitos([(.05, 'whoosh')], int(1.2*S.SR)), 0); som.append(tuple(y)); T += L
    n1 = int(FIM*S.SR); som.append((np.zeros((n1, 2)), S.efeitos([(.05, 'impacto_leve')], n1))); TT = T+FIM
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
            j = max(z for z, s in enumerate(seg) if s[0] <= t+1e-6); fr = 'frio' if seg[j][3] else None; m.TOM == fr or m.tom(fr); q = seg[j][2](t-seg[j][0])
        for a, b, x, s in LG:
            if a-.02 <= t < b and t < T:
                y = 1330; o = 1.
                m.ret(q, 540-x.w/2+10, y-x.h*.47, 540+x.w/2-10, y+x.h*.47, m.PRETO, .55)
                s = cv2.GaussianBlur(cv2.dilate(x.a, np.ones((9, 9), np.uint8)), (0, 0), 5); m.mistura_seg(q, s, 540, y, (0, 0, 0), .9); x.por(q, 540, y, o)
        p.stdin.write(q.tobytes())
        if i % max(1, NQ//8) == NQ//16: prova.append(cv2.resize(q, (360, 640), interpolation=cv2.INTER_AREA))
    p.stdin.close(); assert p.wait() == 0
    cv2.imwrite(f'{EP}render/prova_s{k}.jpg', np.hstack(prova[:8]))
    v, fx = S.junta(som); mx = v+S.cama([(0, len(v)/S.SR, tm)], some, [], v)+fx; I = S.grava(mx, f'{EP}render/s{k}.wav'); out = f'{EP}saida/short{k}_{nome}.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'{EP}render/s{k}.mp4','-i',f'{EP}render/s{k}.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out], check=True)
    print(f'Short {k}: {TT:.1f}s', flush=True)
if __name__ == '__main__':
    from multiprocessing import Pool
    os.makedirs(EP+'saida', exist_ok=True)
    with Pool(4, maxtasksperchild=1) as p: p.map(faz, [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4], chunksize=1)
