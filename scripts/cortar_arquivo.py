"""Corta trechos de filmes de arquivo para episodios/<ep>/fontes/arquivo. Lista: trechos.txt (nome|filme|início|duração|descrição).
uso: cortar_arquivo.py ep001 PASTA_DOS_FILMES [-f]. Os filmes inteiros não ficam no repositório: baixar do archive.org (endereços em licencas.csv)."""
import subprocess,os,sys
from multiprocessing import Pool
S=sys.argv[2]+'/'; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','episodios',sys.argv[1],'fontes','arquivo','')
F=dict(V='VulnerabilityToCovertAttack.mp4',M='mental_hospital.mp4',O='OfficeEt1950.mp4',L='gov.archives.arc.47097.ogv',E='gov.archives.arc.896138.ogv',N='Arteries1941.mp4',S='SanFranc1940.mp4',F='FreedomH1956.mp4',T='ThirdAve1950.mp4',B='a-bomb_blast_effects.mp4',K='Communis1952.mp4',D='DuckandC1951.mp4',P='gov.archives.arc.35142.ogv',G='gov.archives.arc.28215.mpeg',I='gov.archives.arc.37025.r1.mpeg')
def f(l):
    n,k,a,d=l.split('|')[:4]; o=f'{D}{n}.mp4'
    if os.path.exists(o) and '-f' not in sys.argv: return
    if k not in F or not os.path.exists(S+F[k]): return print('sem fonte',n)
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',a,'-i',S+F[k],'-t',d,'-an','-vf','yadif=deint=interlaced,crop=iw*0.965:ih*0.965,scale=864:648:flags=lanczos,setsar=1,unsharp=5:5:0.5'+(',eq=contrast=1.75:brightness=-0.02:gamma=0.85' if k=='I' else ''),'-r','24','-c:v','libx264','-crf','25','-preset','fast','-pix_fmt','yuv420p',o],capture_output=True,text=True)
    if r.returncode: print(n,r.stderr[-200:])
if __name__=='__main__':
    L=[l.strip() for l in open(D+'trechos.txt') if '|' in l and l[0]!='#']
    with Pool(4) as p: p.map(f,L,chunksize=1)
