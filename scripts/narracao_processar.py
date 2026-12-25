"""Baixa a narracao do ElevenLabs, confere com o roteiro e insere as pausas.
Uso: narracao_processar.py STATUS.json ROTEIRO.md PASTA_NARRACAO SESSAO=CENA ..."""
import sys, re, json, subprocess, pathlib, difflib
import numpy as np, requests, soundfile as sf
status, roteiro, pasta = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
mapa = dict(a.split("=") for a in sys.argv[4:])
raw = open(status).read(); d = json.loads(raw[raw.index("{"):])
SR = 44100
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def cena_tokens(n):
    t = open(roteiro).read().split(f"### CENA {n} ")[1].split("### CENA")[0]
    t = t.split("- **NARRAÇÃO**:")[1].split("- **SOM**")[0].replace("*", "")
    out = []                               # palavras; pausa fica presa a palavra anterior
    for m in re.finditer(r"\[pausa ([\d.]+)\]|(\S+)", t):
        if m[1]: out[-1][1] = float(m[1])
        elif norm(m[2]): out.append([m[2], 0.0])
    return out
links = {l["generation_id"]: l["fallback_download_url"] for l in d["generation_links"]}
media = {m["generation_id"]: m for m in d["media"]}
(pasta / "bruto").mkdir(parents=True, exist_ok=True)
total = 0; resumo = []
for gid, url in links.items():
    sess = url.split("content_generation/")[1].split("/")[0]
    n = mapa[sess]; br = pasta / "bruto" / f"ep001_cena{n}.mp3"
    if not br.exists():
        r = requests.get(url, timeout=120); r.raise_for_status(); br.write_bytes(r.content)
    pcm = subprocess.run(["ffmpeg","-v","error","-i",br,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    x = np.frombuffer(pcm, np.float32)
    if not media[gid].get("words"):
        print("CENA", n, "sem tempos de palavra; duracao %.1f" % (len(x)/SR)); continue
    ws, tag = [], False
    for w in media[gid]["words"]:
        if w["text"].startswith("["): tag = True
        if not tag and norm(w["text"]): ws.append(w)
        if w["text"].endswith("]"): tag = False
    tk = cena_tokens(n[:2])
    a, b = [norm(t[0]) for t in tk], [norm(w["text"]) for w in ws]
    if a != b:
        print("CENA", n, "DIFERE:", [(o, a[i:j], b[k:l]) for o,i,j,k,l in difflib.SequenceMatcher(None,a,b,False).get_opcodes() if o!="equal"]); continue
    h = SR // 100; e = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
    thr = max(0.004, np.percentile(e, 95) * 0.06)
    partes, pos, desloc, tempos = [], 0, 0.0, []
    for i, (t, p) in enumerate(tk):
        tempos.append([t, round(ws[i]["start"]+desloc, 3), round(ws[i]["end"]+desloc, 3)])
        if not p: continue
        if i + 1 == len(tk):
            partes += [x[pos:], np.zeros(int(p*SR), np.float32)]; pos = len(x); continue
        lo = int((ws[i]["start"]+ws[i]["end"])/2*100); hi = min(len(e), int(ws[i+1]["start"]*100)+15)
        best, cur = (0, lo), 0
        for k in range(lo, hi):
            cur = cur+1 if e[k] < thr else 0
            if cur > best[0]: best = (cur, k)
        gap = best[0]/100
        if not gap:
            print("cena", n, "sem silencio apos", t); 
            best = (1, lo + int(np.argmin(e[lo:hi])))
        c = int((best[1]-best[0]/2)*h); add = max(0, p-gap)
        partes += [x[pos:c], np.zeros(int(add*SR), np.float32)]; pos = c; desloc += add
    partes.append(x[pos:]); y = np.concatenate(partes)
    wav = pasta / "tmp.wav"; sf.write(wav, y, SR)
    subprocess.run(["ffmpeg","-v","error","-y","-i",wav,"-b:a","192k",pasta/f"ep001_cena{n}.mp3"],check=True); wav.unlink()
    (pasta/f"ep001_cena{n}.json").write_text(json.dumps({"duracao":round(len(y)/SR,3),"palavras":tempos}))
    falha = 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
    resumo.append((n, len(x)/SR, len(y)/SR, len(tk), falha, np.abs(x).max())); total += len(y)/SR
for r in sorted(resumo): print("cena %s bruto %.1fs final %.1fs palavras %d wpm %.0f rms %.1f pico %.2f"%(r[0],r[1],r[2],r[3],r[3]/r[1]*60,r[4],r[5]))
print("total", round(total,1), "s", len(resumo), "cenas; status", d["status_counts"], "creditos", sum(g["price"]["credits"] for g in d["generations"]))
