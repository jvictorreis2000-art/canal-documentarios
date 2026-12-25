"""Mixagem do EP001. Tudo por código, 48 kHz estéreo. Trilha -12 dB sob a voz."""
import sys, os, subprocess, json, functools
import numpy as np
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); EP = RAIZ+'/episodios/ep001/'; SR = 48000
@functools.lru_cache(None)
def ler(p, vel=1.0):
    f = ['-af', f'asetrate={int(SR*vel)},aresample={SR}'] if vel != 1 else []
    b = subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac','2',*(['-af', f'aresample={SR},asetrate={int(SR*vel)},aresample={SR}'] if f else []),'-f','f32le','-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
db = lambda x: 10**(x/20)
def rms(a): return np.sqrt((a**2).mean()+1e-12)
def sfx(nome, vel=1.0): return ler(f'{RAIZ}/assets/sfx/{nome}.mp3', vel)
def narr(n): return ler(f'{EP}narracao/ep001_cena{n:02d}.mp3')
# efeitos pontuais: cena -> [(t, arquivo, pico em dB, {fade...})]
PONTOS = {
 1: [(0.3,'impacto_grave_2',-14),(5.0,'caixa_arrastar_2',-24),(10.42,'papel_estalo_1',-11),(12.0,'papel_folhear_1',-24),(17.6,'papel_estalo_2',-20)],
 2: [(0.2,'caixa_arrastar_1',-22),(12.2,'papel_folhear_2',-22),(28.55,'maquina_escrever_1',-19,1.7),(28.4,'impacto_grave_1',-14)],
 4: [(0.0,'whoosh_transicao_2',-22),(27.6,'whoosh_transicao_1',-22),(28.7,'impacto_grave_2',-20)],
 5: [(4.4,'papel_folhear_2',-24),(12.8,'maquina_escrever_2',-24,3.0),(20.1,'papel_folhear_1',-25),(28.5,'impacto_grave_1',-9)],
 6: [(0.0,'whoosh_transicao_2',-24),(25.4,'riser_tensao_2',-24)],
 7: [(27.2,'whoosh_transicao_2',-26),(51.3,'impacto_grave_2',-24),(56.2,'telefone_antigo_1',-17)],
 8: [(11.55,'impacto_grave_2',-15),(12.6,'whoosh_transicao_1',-24),(34.65,'impacto_grave_1',-18),(36.1,'papel_folhear_2',-24),(43.9,'papel_folhear_1',-26)],
 9: [(15.2,'papel_estalo_2',-20)],
 10: [(8.4,'maquina_escrever_2',-26,2.5),(12.0,'whoosh_transicao_2',-25)],
 11: [(2.75,'impacto_grave_2',-15)],
 12: [(5.9,'papel_folhear_2',-24),(15.6,'whoosh_transicao_2',-26)],
 13: [(0.0,'whoosh_transicao_2',-24)],
 14: [(4.0,'impacto_grave_2',-22)],
 15: [(4.3,'maquina_escrever_2',-25,2.0),(6.5,'whoosh_transicao_2',-25),(23.9,'whoosh_transicao_1',-26)],
 16: [(0.0,'whoosh_transicao_2',-24),(9.3,'papel_folhear_1',-25),(28.52,'papel_estalo_1',-11),(29.4,'papel_folhear_2',-25)],
 17: [(0.1,'caixa_arrastar_2',-20),(3.5,'papel_folhear_2',-25),(10.65,'impacto_grave_2',-16),(17.1,'papel_folhear_1',-23),(22.3,'caixa_arrastar_1',-20)],
 18: [(3.0,'papel_folhear_2',-25),(10.2,'maquina_escrever_2',-25,2.0),(18.4,'papel_folhear_1',-25)],
 19: [(4.45,'impacto_grave_2',-18)],
 20: [(6.2*i+.15,'piano_nota_grave_1',-20) for i in range(6)],
}
# ambientes em laço: cena -> (arquivo, rms dB, ini, fim)
AMB = {1:[('corredor_hospital_1',-45,2.4,11.7)], 6:[('floresta_noite_1',-42,0,31.2)], 7:[('cidade_noite_1950_1',-39,33,65.17)], 10:[('cidade_noite_1950_2',-46,0,29),('jazz_abafado_1',-37,0,29.3)],
 11:[('jazz_abafado_1',-37,0,16.6)], 12:[('corredor_hospital_2',-45,12,23)], 13:[('corredor_hospital_1',-42,5,22.4)], 14:[('fita_chiado_1',-40,0,47.95)], 19:[('corredor_hospital_1',-45,0,34.2)]}
# trilha: cena -> (velocidade do drone, ganho dB). velocidade menor = mais grave
DRONE = {1:(1,0),2:(1,1),4:(1,0),5:(1,0),6:(.9,-3),7:(.9,-2),8:(.8,1),9:(.75,0),10:(1,-1),11:(.8,0),12:(.9,2),13:(.9,-2),14:(.9,-3),15:(1,0),16:(1,0),17:(1.06,2),18:(1,1),19:(1,0)}
# trechos sem trilha (s, dentro da cena)
CALA = {7:[(37.9, 52.6)], 18:[(27.3, 29.8)], 19:[(34.75, 40)]}

def laco(a, n, x=int(.5*SR)):
    a = a.copy(); r = np.linspace(0, 1, x)[:, None]; c = a[:-x].copy(); c[:x] = a[:x]*np.sqrt(r)+a[-x:]*np.sqrt(1-r)
    return np.tile(c, (n//len(c)+1, 1))[:n]
def borda(a, ini, fim):
    a = a.copy(); i, f = int(ini*SR), int(fim*SR)
    if i: a[:i] *= np.linspace(0, 1, i)[:, None]
    if f: a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a
def soma(m, a, t):
    i = int(t*SR); s = max(0, -i); i = max(0, i); n = min(len(a)-s, len(m)-i)
    if n > 0: m[i:i+n] += a[s:s+n]
def suave(x, seg):
    """média móvel (envelope)"""
    n = max(1, int(seg*SR)); c = np.cumsum(np.concatenate([np.zeros(n), x, np.zeros(1)])); return ((c[n:]-c[:-n])/n)[:len(x)]
def ducking(voz):
    e = np.sqrt(suave((voz**2).mean(1), .05)); g = (e > db(-45)).astype(np.float64)
    k = int(.18*SR); g = np.minimum(1, suave(g, .45)*2.2); g = np.roll(g, -k); return np.clip(g, 0, 1)

def cena_som(n, dur):
    """devolve (voz, trilha, efeitos) da cena"""
    N = int(round(dur*SR)); v = np.zeros((N, 2)); tr = np.zeros((N, 2)); fx = np.zeros((N, 2))
    if n in DRONE:
        a = narr(n); a = a*(db(-20)/rms(a[np.abs(a).max(1) > db(-40)])); soma(v, borda(a, .01, .03), 0)
    if n in DRONE:
        ve, g = DRONE[n]; d = laco(sfx('drone_grave_1', ve), N+SR); d = d*(db(-27+g)/rms(d)); m = np.ones(N)
        for a, b in CALA.get(n, []):
            i, j = int(a*SR), min(N, int(b*SR)); f = int((.9 if n != 19 else .05)*SR); m[i:j] = 0
            m[max(0, i-f):i] *= np.linspace(1, 0, min(f, i)); jj = min(N, j+2*SR); m[j:jj] *= np.linspace(0, 1, 2*SR)[:jj-j]
        tr += d[:N]*m[:, None]
    for f, g, a, b in AMB.get(n, []):
        L = int((min(b, dur)-a)*SR); x = laco(sfx(f), L); soma(fx, borda(x*(db(g)/rms(x)), 1.0, .8), a)
    for p in PONTOS.get(n, []):
        x = sfx(p[1]); x = x*(db(p[2])/np.abs(x).max())
        if len(p) > 3: x = borda(x[:int(p[3]*SR)], .005, .25)
        soma(fx, borda(x, .003, .05), p[0])
    if n == 3:
        x = sfx('vinheta_base_1'); soma(fx, borda(x*(db(-7)/np.abs(x).max()), 0, .3), 0)
        x = ler(RAIZ+'/assets/marca/voz/vinheta_voz_grave.mp3'); x = x*(db(-19)/rms(x)); soma(v, borda(x, .02, .1), 2.3)
        x = sfx('impacto_grave_2'); soma(fx, x*(db(-13)/np.abs(x).max()), 2.3); x = sfx('papel_folhear_1'); soma(fx, borda(x*(db(-24)/np.abs(x).max()), 0, .1), .5)
    if n == 20:
        d = laco(sfx('drone_grave_1', .8), N); tr += borda(d*(db(-39)/rms(d)), 2.0, .5)
    if n == 21:
        d = laco(sfx('drone_grave_1'), N); tr += borda(d*(db(-27)/rms(d)), 1.0, 4.0)
    return v, tr, fx

def mistura(partes):
    v, tr, fx = [np.concatenate([p[i] for p in partes]) for i in range(3)]
    d = ducking(v); g = 10**(-12*d/20)
    # emenda suave das trilhas entre cenas: já casadas em nível; ducking contínuo
    return v+tr*g[:, None]+fx*(10**(-3*d/20))[:, None], v, tr*g[:, None]
def grava(m, out, alvo=-14):
    """loudnorm em 2 passos (linear quando possível)"""
    b = m.astype(np.float32).tobytes(); e = ['-f','f32le','-ar',str(SR),'-ac','2','-i','-']
    r = subprocess.run(['ffmpeg','-hide_banner','-nostats',*e,'-af',f'alimiter=limit=0.7:level=0,loudnorm=I={alvo}:TP=-1.5:LRA=11:print_format=json','-f','null','-'], input=b, capture_output=True).stderr.decode()
    j = json.loads(r[r.rindex('{'):r.rindex('}')+1])
    # ganho fixo + limitador: preserva os silêncios (o modo dinâmico do loudnorm os levantaria)
    g = alvo-float(j['input_i'])
    for _ in range(3):
        f = f'alimiter=limit=0.7:level=0,volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=0,aresample={SR}'
        subprocess.run(['ffmpeg','-y','-v','error',*e,'-af',f,'-c:a','pcm_s16le',out], input=b, check=True)
        r = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','ebur128=peak=true','-f','null','-'], capture_output=True).stderr.decode()
        t = r[r.rindex('Summary'):]; I = float(t.split('I:')[1].split()[0]); pk = float(t.split('Peak:')[1].split()[0])
        if abs(I-alvo) < .2: break
        g += alvo-I
    print(f'{os.path.basename(out)}: {I} LUFS, pico {pk} dBTP'); return I, pk
