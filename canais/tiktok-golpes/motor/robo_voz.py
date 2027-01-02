"""robô de voz gratuito (Qwen3-TTS Base, Apache 2.0), sem treino: imita um trecho de referência de cada clima,
gera N versões de cada frase e fica com a mais parecida e com o ritmo mais natural.
uso: /opt/vozqwen/bin/python motor/robo_voz.py MODELO FALA.txt SAIDA.wav [N=2]
FALA.txt: uma linha por bloco, "clima|texto|pausa". Climas em motor/climas.json"""
import sys, json, time, os, re, warnings; warnings.filterwarnings('ignore')
import numpy as np, torch, soundfile as sf, librosa
from qwen_tts import Qwen3TTSModel
modelo, fala, saida = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 2; B = os.path.dirname(os.path.abspath(__file__))+'/'
torch.set_num_threads(4); t0 = time.time()
m = Qwen3TTSModel.from_pretrained(modelo, device_map='cpu', dtype=torch.float32, attn_implementation='sdpa'); print('carregou %.0fs' % (time.time()-t0), flush=True)
emb = lambda x, sr: (lambda e: e/np.linalg.norm(e))(np.asarray(m.model.extract_speaker_embedding(librosa.resample(np.asarray(x, 'float32'), orig_sr=sr, target_sr=24000), 24000).detach().float()).ravel())
C = {}
for k, c in json.load(open(B+'climas.json')).items():
    x, sr = librosa.load(B+'../'+c['arquivo'], sr=24000, offset=c['de'], duration=c['ate']-c['de']); f = librosa.pyin(x, fmin=70, fmax=350, sr=sr)[0]
    C[k] = dict(p=m.create_voice_clone_prompt(ref_audio=(x, sr), ref_text=c['texto']), e=emb(x, sr), tom=float(np.nanmedian(f)), cps=len(c['texto'])/(c['ate']-c['de']))
    print(k, 'tom %.0f Hz, %.1f letras/s' % (C[k]['tom'], C[k]['cps']), flush=True)
def nota(x, sr, c, txt):
    s = float(emb(x, sr) @ c['e']); f = np.nanmedian(librosa.pyin(x, fmin=70, fmax=350, sr=sr)[0]); r = len(txt)/(len(x)/sr)
    return s-.5*abs(np.log2(f/c['tom']))-.25*abs(np.log2(r/c['cps'])), s, f, r  # parecido, no tom certo, no ritmo certo
out = []
for l in open(fala, encoding='utf8').read().strip().split('\n'):
    k, txt, p = l.split('|'); c = C[k]; t = time.time(); best = None; torch.manual_seed(len(out)+1)
    ws, sr = m.generate_voice_clone(text=[txt]*N, language=['Portuguese']*N, voice_clone_prompt=c['p']*N, max_new_tokens=400)
    for w in ws:
        w = librosa.effects.trim(np.asarray(w, 'float32'), top_db=38)[0]; n = nota(w, sr, c, txt); print('   nota %.2f parecido %.3f tom %.0f ritmo %.1f' % n, flush=True)
        if best is None or n[0] > best[0]: best = (n[0], w)
    print('%s %.1fs em %.0fs: %s' % (k, len(best[1])/sr, time.time()-t, txt[:50]), flush=True); out += [best[1], np.zeros(int(float(p)*sr), 'float32')]
sf.write(saida, np.concatenate(out), sr); print('fechou', saida)
