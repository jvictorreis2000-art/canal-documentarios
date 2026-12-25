"""Junta as cenas renderizadas + som + legendas .srt"""
import sys, os, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, som_ep001 as S, cenas_ep001 as E
EP = S.EP; ORD = E.ORDEM; FR = {}
if __name__ == '__main__':
  for n in ORD: FR[n] = int(subprocess.check_output(['ffprobe','-v','0','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'{EP}render/c{n:02d}.mp4']).decode().strip().strip(','))
def tempo(s): ms = int(round(s*1000)); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def srt(ini):
    L = []
    for n in ORD:
        p = f'{EP}narracao/ep001_cena{n:02d}.json'
        if not os.path.exists(p): continue
        W = json.load(open(p))['palavras']; bl = []
        for i, w in enumerate(W):
            bl.append(w); tx = ' '.join(x[0] for x in bl); fim = i == len(W)-1
            if fim or tx[-1] in '.?!"”' or (len(tx) > 42 and tx[-1] in ',:') or len(tx) > 66 or W[i+1][1]-w[2] > .7:
                prox = W[i+1][1] if not fim else 1e9
                L.append((ini[n]+bl[0][1], ini[n]+min(max(bl[-1][2]+.25, bl[0][1]+1.0), prox-.04), tx)); bl = []
    o = []
    for i, (a, b, tx) in enumerate(L):
        if len(tx) > 42:
            k = min((j for j, c in enumerate(tx) if c == ' '), key=lambda j: abs(j-len(tx)/2)); tx = tx[:k]+'\n'+tx[k+1:]
        o.append(f'{i+1}\n{tempo(a)} --> {tempo(b)}\n{tx}\n')
    open(f'{EP}saida/ep001_mkultra.srt', 'w').write('\n'.join(o)); print(len(o), 'legendas')
def mix(ini, dur):
    v, fx = S.junta([S.cena_som(n, dur[n]) for n in ORD]); T = len(v)/S.SR; bl = []
    for n in ORD:
        tm = S.TEMA[E.ATO[n]]
        if bl and bl[-1][2] == tm: bl[-1][1] = ini[n]+dur[n]
        else: bl.append([ini[n], ini[n]+dur[n], tm])
    bl[-1][1] = T; some = [ini[n]+E.anc(n, a) for n, a in S.SOME]; dados = [(ini[n], ini[n]+dur[n]) for n in S.DADOS]
    tr = S.cama(bl, some, dados, v); print('blocos', [(round(a), round(b), t) for a, b, t in bl])
    fim = np.ones(len(v)); i = int((ini[20]-.2)*S.SR); j = int((ini[21])*S.SR); fim[i:j] = S.db(-6)   # tela preta: trilha quase some, só o piano
    return v+tr*fim[:, None]+fx*10**(-2*S.ducking(v)/20)[:, None], v, tr, fx
if __name__ == '__main__':
    os.makedirs(EP+'saida', exist_ok=True); ini = {}; t = 0
    for n in ORD: ini[n] = t/30; t += FR[n]
    dur = {n: FR[n]/30 for n in ORD}
    json.dump(ini, open(EP+'render/inicio.json', 'w')); srt(ini); m, v, tr, fx = mix(ini, dur); S.grava(m, EP+'render/mix.wav')
    open(EP+'render/lista.txt', 'w').write(''.join(f"file 'c{n:02d}.mp4'\n" for n in ORD))
    out = EP+'saida/ep001_mkultra_1080p.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',EP+'render/lista.txt','-i',EP+'render/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out], check=True)
    print(subprocess.check_output(['ffprobe','-v','0','-show_entries','format=duration,size','-of','csv=p=0',out]).decode())
    for n in ORD: print(n, f'{int(ini[n]//60)}:{ini[n]%60:04.1f}', end=' | ')
