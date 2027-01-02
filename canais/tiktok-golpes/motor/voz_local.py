"""voz gratuita, sem cota (Chatterbox pt-BR, licença MIT), rodando nesta máquina.
uso: /opt/vozlocal/bin/python voz_local.py SAIDA.wav REFERENCIA.wav|- "texto" [emocao 0.5] [cfg 0.5]
a referência é a gravação do dono da voz (10 s ou mais, sem barulho); '-' usa a voz padrão do programa"""
import sys, re, time, torch, numpy as np, soundfile as sf
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
import chatterbox.mtl_tts as M; _l = M.S3Gen.load_state_dict
def _solto(self, d, *a, **k):  # os pesos v3 não trazem dois filtros fixos, que o programa já calcula sozinho
    r = _l(self, d, strict=False); assert set(r.missing_keys) <= {'tokenizer._mel_filters', 'tokenizer.window'} and not r.unexpected_keys, r; return r
M.S3Gen.load_state_dict = _solto
saida, ref, texto = sys.argv[1:4]; emo, cfg = [float(x) for x in (sys.argv[4:6]+['.5', '.5'][len(sys.argv[4:6]):])]
import os; torch.set_num_threads(int(os.environ.get("FIOS", 4))); torch.manual_seed(7); t0 = time.time(); m = C.from_local('/opt/vozlocal/modelo', 'cpu'); print('carregou em %.0fs' % (time.time()-t0), flush=True)
if ref != '-': m.prepare_conditionals(ref, exaggeration=emo)
blocos, at = [], ''  # frases juntas até ~180 letras: blocos curtos saem mais estáveis
for f in re.split(r'(?<=[.?!…])\s+', texto.strip()):
    if at and len(at)+len(f) > 180: blocos.append(at); at = ''
    at = (at+' '+f).strip()
blocos.append(at); partes = []
for b in blocos:
    t = time.time(); w = m.generate(b, 'pt', exaggeration=emo, cfg_weight=cfg).squeeze(0).numpy(); partes += [w, np.zeros(int(.18*m.sr), 'float32')]; print('%.1fs de áudio em %.0fs: %s' % (len(w)/m.sr, time.time()-t, b[:50]), flush=True)
sf.write(saida, np.concatenate(partes), m.sr)
