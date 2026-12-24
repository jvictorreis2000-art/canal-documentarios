"""Renderiza cenas em episodios/ep001/render/cNN.mp4 (só imagem). uso: render.py [cenas...]"""
import sys, subprocess, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
def ffw(out, w, h, crf=20):
    return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p',
        '-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-threads','2',out], stdin=subprocess.PIPE)
def um(n):
    import motor as m, cenas_ep001 as E
    t0 = time.time(); c = E.cena(n); N = round(c.dur*30); d = m.RAIZ+'/episodios/ep001/render'; os.makedirs(d, exist_ok=True)
    p = ffw(f'{d}/_c{n:02d}.mp4', m.W, m.H)
    for i in range(N): p.stdin.write(m.acabamento(c.quadro(i/30), i).tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit(f'erro na cena {n}')
    os.replace(f'{d}/_c{n:02d}.mp4', f'{d}/c{n:02d}.mp4')
    print(f'cena {n:02d}: {N} quadros em {time.time()-t0:.0f}s', flush=True)
if __name__ == '__main__':
    L = [int(x) for x in sys.argv[1:]] or [7, 8, 14, 20, 19, 4, 12, 16, 2, 6, 9, 5, 18, 10, 15, 17, 11, 13, 1, 21, 3]
    with Pool(4, maxtasksperchild=1) as p: p.map(um, L, chunksize=1)
