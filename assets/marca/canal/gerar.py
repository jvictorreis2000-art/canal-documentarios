import random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/home/claude/repo-canal/assets/marca/fontes/"
BG=(11,11,12); PAPER=(217,211,199); WHITE=(242,240,235); AMBER=(200,150,46); RED=(142,43,35)
def serif(s): return ImageFont.truetype(F+"LibreBaskerville.ttf", s)
def mono(s,b=False): return ImageFont.truetype(F+("IBMPlexMono-Bold.ttf" if b else "IBMPlexMono-Regular.ttf"), s)
def grain_vignette(img, g=7, v=0.55):
    a=np.asarray(img).astype(np.int16); h,w=a.shape[:2]
    rng=np.random.default_rng(7); a=a+rng.normal(0,g,(h,w,1)).astype(np.int16)
    y,x=np.ogrid[:h,:w]; d=np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2)
    m=np.clip(1-v*np.clip(d-0.35,0,None),0,1)[...,None]
    return Image.fromarray(np.clip(a*m,0,255).astype(np.uint8))
def doc_texture(w,h,seed,alpha=40):
    """linhas de 'documento datilografado' abstratas, com tarjas de censura"""
    random.seed(seed); L=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(L)
    y=40
    while y<h-20:
        x=60
        while x<w-60:
            ln=random.randint(18,120)
            if random.random()<0.10: d.rectangle([x,y-9,x+ln*2,y+9],fill=(0,0,0,230))   # tarja
            else: d.line([x,y,x+ln,y],fill=PAPER+(alpha,),width=3)
            x+=ln+random.randint(10,28)
        y+=random.choice([30,30,30,64])
    return L

# ---------- FOTO DE PERFIL 800x800 ----------
S=800; img=Image.new("RGB",(S,S),BG)
img.paste(doc_texture(S,S,3,28),(0,0),doc_texture(S,S,3,28))
d=ImageDraw.Draw(img)
d.ellipse([110,110,690,690],outline=PAPER,width=5)
d.ellipse([132,132,668,668],outline=PAPER+(),width=1)
f=serif(400); bb=d.textbbox((0,0),"?",font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
d.text(((S-tw)/2-bb[0],(S-th)/2-bb[1]-45),"?",font=f,fill=AMBER)
# tarja de censura atravessando
d.rectangle([225,585,575,633],fill=BG); d.rectangle([225,585,575,633],outline=PAPER,width=2)
m=mono(30,True); t="CASE FILE"; bb=d.textbbox((0,0),t,font=m)
d.text(((S-(bb[2]-bb[0]))/2-bb[0],609-(bb[1]+bb[3])/2),t,font=m,fill=PAPER)
img=grain_vignette(img,6,0.45); img.save("foto_perfil_800.png")
img.resize((98,98),Image.LANCZOS).resize((392,392),Image.NEAREST).save("_preview_perfil_98px.png")

# ---------- CAPA 2560x1440 (área segura central 1546x423) ----------
W,H=2560,1440; cap=Image.new("RGB",(W,H),BG)
tex=doc_texture(W,H,11,34); cap.paste(tex,(0,0),tex)
# faixa central escurecida para leitura
ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
od.rectangle([0,H/2-300,W,H/2+300],fill=BG+(225,))
ov=ov.filter(ImageFilter.GaussianBlur(40)); cap.paste(ov,(0,0),ov)
d=ImageDraw.Draw(cap)
cx,cy=W//2,H//2
title="Has Anyone Told You This?"
f=serif(94); bb=d.textbbox((0,0),title,font=f); tw=bb[2]-bb[0]
d.text((cx-tw/2-bb[0],cy-85),title,font=f,fill=WHITE)
# o "?" em âmbar
qx=cx-tw/2-bb[0]+d.textlength(title[:-1],font=f)
d.text((qx,cy-85),"?",font=f,fill=AMBER)
d.line([cx-300,cy+60,cx+300,cy+60],fill=AMBER,width=3)
sub="REAL CASES  ·  DECLASSIFIED DOCUMENTS  ·  THE PARTS THEY LEFT OUT"
m=mono(34); bb=d.textbbox((0,0),sub,font=m)
d.text((cx-(bb[2]-bb[0])/2,cy+92),sub,font=m,fill=PAPER)
# carimbo
st="DECLASSIFIED"; sm=mono(40,True); sbb=d.textbbox((0,0),st,font=sm)
stamp=Image.new("RGBA",(sbb[2]+60,sbb[3]+40),(0,0,0,0)); sd=ImageDraw.Draw(stamp)
sd.rectangle([4,4,stamp.width-5,stamp.height-5],outline=RED+(210,),width=5)
sd.text((30,14),st,font=sm,fill=RED+(210,)); stamp=stamp.rotate(-8,expand=True,resample=Image.BICUBIC)
cap.paste(stamp,(cx+840,cy-150),stamp)
cap=grain_vignette(cap,6,0.5); cap.save("capa_2560x1440.png")
# prévia com marcação da área segura
pv=cap.copy(); pd=ImageDraw.Draw(pv)
pd.rectangle([(W-1546)//2,(H-423)//2,(W+1546)//2,(H+423)//2],outline=(0,255,0),width=4)
pd.rectangle([(W-2560)//2,(H-423)//2,(W+2560)//2,(H+423)//2],outline=(0,140,255),width=3)
pv.resize((1280,720)).save("_preview_capa_area_segura.png")
